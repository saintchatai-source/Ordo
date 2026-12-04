"""Optional local-only Transformer collection and pre-answer intervention hooks.

Importing Ordo never imports a tensor runtime. No model is downloaded by this
adapter: an explicitly pinned local checkpoint is required.
"""
import hashlib
import math
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path

from .core import digest
from .providers import Completion


def checkpoint_digest(directory):
    root = Path(directory)
    if not root.is_dir():
        raise ValueError('A local checkpoint directory is required')
    records = []
    for p in sorted(root.rglob('*')):
        if p.is_file() and not any(part.startswith('.') for part in p.relative_to(root).parts):
            h = hashlib.sha256()
            with p.open('rb') as handle:
                for chunk in iter(lambda: handle.read(1024*1024), b''):
                    h.update(chunk)
            records.append((str(p.relative_to(root)), h.hexdigest()))
    if not records:
        raise ValueError('Checkpoint directory is empty')
    return digest(records)


def configuration(value):
    defaults = {'provider': 'local_transformers', 'model': '', 'checkpoint_sha256': '',
                'device': 'cpu', 'precision': 'float32', 'layers': [7, 14, 21],
                'seed': 0, 'temperature': 0., 'max_input_tokens': 1024,
                'max_output_tokens': 128, 'max_calls': 50000, 'max_recording_bytes': 10*1024**3,
                'min_interval_seconds': 0., 'runtime_versions': None}
    if not isinstance(value, dict) or set(value)-set(defaults):
        raise ValueError('Unknown local Transformer settings')
    c = defaults | value
    if not isinstance(c['model'], str) or not c['model'].strip():
        raise ValueError('Local model path is required')
    sha = c['checkpoint_sha256']
    if not isinstance(sha, str) or len(sha) != 64 or any(x not in '0123456789abcdef' for x in sha):
        raise ValueError('Pin checkpoint_sha256 using ordo checkpoint before a local run')
    if c['provider'] != 'local_transformers' or c['precision'] not in ('float32', 'float16', 'bfloat16'):
        raise ValueError('Unsupported local provider or precision')
    if c['device'] not in ('cpu', 'cuda', 'mps'):
        raise ValueError('Local device must be cpu, cuda or mps')
    if (not isinstance(c['layers'], list) or not c['layers'] or len(c['layers']) > 3
            or any(type(n) is not int or n < 1 for n in c['layers']) or len(set(c['layers'])) != len(c['layers'])):
        raise ValueError('Select one to three distinct one-based decoder layers')
    for name, lo, hi in [('seed', 0, 2**32-1), ('max_input_tokens', 32, 32768),
                         ('max_output_tokens', 1, 8192), ('max_calls', 1, 1000000),
                         ('max_recording_bytes', 1024, 100*1024**3)]:
        if type(c[name]) is not int or not lo <= c[name] <= hi:
            raise ValueError('Invalid local ' + name)
    for name, upper in [('temperature', 2), ('min_interval_seconds', 60)]:
        if type(c[name]) not in (int, float) or not math.isfinite(c[name]) or not 0 <= c[name] <= upper:
            raise ValueError('Invalid local ' + name)
    try:
        runtime = {name: version(name) for name in ('torch', 'transformers')}
    except PackageNotFoundError:
        runtime = None
    if c['runtime_versions'] is not None and c['runtime_versions'] != runtime:
        raise ValueError('Pinned local runtime versions differ from the installed runtime')
    c['runtime_versions'] = runtime
    return c


class LocalProvider:
    def __init__(self, settings):
        self.config = configuration(settings)
        self.checkpoint = checkpoint_digest(self.config['model'])
        if self.checkpoint != self.config['checkpoint_sha256']:
            raise ValueError('Local checkpoint differs from the frozen fingerprint')
        try:
            import torch
            import transformers
        except ImportError:
            raise ValueError('Install the optional ordo-bench[internals] dependencies for local collection') from None
        self.torch, self.transformers = torch, transformers
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(
            self.config['model'], local_files_only=True, trust_remote_code=False)
        self.model = transformers.AutoModelForCausalLM.from_pretrained(
            self.config['model'], local_files_only=True, trust_remote_code=False,
            use_safetensors=True, torch_dtype=getattr(torch, self.config['precision']))
        self.model.to(self.config['device']).eval()
        self.layers = getattr(getattr(self.model, 'model', None), 'layers', None)
        if self.layers is None or max(self.config['layers']) > len(self.layers):
            raise ValueError('This adapter requires an accessible model.model.layers decoder with the selected layers')

    def complete(self, messages, context):
        return self.generate(messages, context['trial_id'])

    def generate(self, messages, trial_id, intervention=None):
        torch = self.torch
        text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(text, return_tensors='pt', truncation=False).to(self.config['device'])
        length = inputs['input_ids'].shape[-1]
        if length > self.config['max_input_tokens']:
            raise ValueError('Prompt exceeds frozen input-token cap; no facts were truncated')
        captured, handles = {}, []
        for layer in self.config['layers']:
            def hook(module, args, output, layer=layer):
                if str(layer) in captured:
                    return output
                state = output[0] if isinstance(output, tuple) else output
                captured[str(layer)] = state[0, -1, :].detach().float().cpu().tolist()
                if intervention is None or intervention['layer'] != layer:
                    return output
                vector = intervention['vector']
                if len(vector) != state.shape[-1] or any(type(v) not in (int, float) or not math.isfinite(v) for v in vector):
                    raise ValueError('Intervention has invalid dimension or nonfinite values')
                changed = state.clone()
                changed[:, -1, :] += torch.tensor(vector, device=state.device, dtype=state.dtype)*intervention['alpha']
                return (changed,) + output[1:] if isinstance(output, tuple) else changed
            handles.append(self.layers[layer-1].register_forward_hook(hook))
        seed = (self.config['seed'] + int(digest(trial_id)[:8], 16)) % 2**32
        try:
            torch.manual_seed(seed)
            kwargs = {'max_new_tokens': self.config['max_output_tokens'], 'do_sample': self.config['temperature'] > 0,
                      'pad_token_id': self.tokenizer.pad_token_id if self.tokenizer.pad_token_id is not None else self.tokenizer.eos_token_id}
            if kwargs['do_sample']:
                kwargs['temperature'] = self.config['temperature']
            with torch.inference_mode():
                tokens = self.model.generate(**inputs, **kwargs)
        finally:
            for handle in handles:
                handle.remove()
        raw = self.tokenizer.decode(tokens[0, length:], skip_special_tokens=True)
        telemetry = {'stage': 'pre_answer', 'position': 'final_prompt_token', 'layers': captured,
                     'checkpoint_sha256': self.checkpoint, 'prompt_sha256': digest(messages),
                     'runtime': {'torch': torch.__version__, 'transformers': self.transformers.__version__,
                                 'device': self.config['device'], 'precision': self.config['precision'],
                                 'seed': seed, 'chat_template_sha256': digest(self.tokenizer.chat_template)}}
        return Completion(raw, {'input_tokens': length, 'output_tokens': tokens.shape[-1]-length},
                          'local:' + self.checkpoint, telemetry)
