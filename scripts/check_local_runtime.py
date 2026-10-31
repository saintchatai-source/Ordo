"""Offline integration smoke check using a tiny RANDOM checkpoint, not a real LLM.

Requires the optional internals dependencies. No downloads or network calls.
"""
import argparse
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def check():
    import torch
    import transformers
    from tokenizers import Tokenizer, models, pre_tokenizers
    from ordo.local import LocalProvider, checkpoint_digest
    from ordo.internals import validate_telemetry
    torch.manual_seed(73)
    with tempfile.TemporaryDirectory(prefix='ordo-random-checkpoint-') as temp:
        root=Path(temp)
        tokenizer=Tokenizer(models.WordLevel({'[UNK]':0,'[EOS]':1,'[PAD]':2,'A':3,'B':4,'fixture':5},unk_token='[UNK]'))
        tokenizer.pre_tokenizer=pre_tokenizers.Whitespace()
        fast=transformers.PreTrainedTokenizerFast(tokenizer_object=tokenizer,unk_token='[UNK]',eos_token='[EOS]',pad_token='[PAD]')
        fast.chat_template="{% for message in messages %}{{ message['role'] }}: {{ message['content'] }} {% endfor %}assistant: "
        fast.save_pretrained(root)
        config=transformers.Qwen2Config(vocab_size=8,hidden_size=8,intermediate_size=16,num_hidden_layers=3,
                                        num_attention_heads=2,num_key_value_heads=2,max_position_embeddings=128)
        transformers.Qwen2ForCausalLM(config).save_pretrained(root,safe_serialization=True)
        provider=LocalProvider({'provider':'local_transformers','model':str(root),'checkpoint_sha256':checkpoint_digest(root),
                                'layers':[1,2], 'max_input_tokens':64,'max_output_tokens':2})
        messages=[{'role':'system','content':'fixture'},{'role':'user','content':'A B fixture'}]
        baseline=provider.complete(messages,{'trial_id':'fixture'})
        validate_telemetry(baseline.telemetry,messages)
        steered=provider.generate(messages,'fixture',{'layer':1,'vector':[1.]*8,'alpha':1.})
        assert baseline.telemetry['layers']['1']==steered.telemetry['layers']['1']
        assert baseline.telemetry['layers']['2']!=steered.telemetry['layers']['2']
        assert not any(layer._forward_hooks for layer in provider.layers)
        again=provider.complete(messages,{'trial_id':'fixture'})
        assert baseline.text==again.text and baseline.telemetry==again.telemetry
        assert baseline.usage['input_tokens']>0
    return {'status':'passed','fixture':'randomly initialized 3-layer Qwen2 with synthetic tokenizer',
            'torch':torch.__version__,'transformers':transformers.__version__,
            'checks':['local-only checkpoint loading','pre-answer extraction','selective first-prefill hook','hook removal','replay determinism'],
            'downloaded_models':0,'network_model_calls':0,'real_model_validation':False}


if __name__=='__main__':
    import json
    from ordo.storage import atomic_json,analysis_digest
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    result=check();result['analysis_sha256']=analysis_digest()
    atomic_json(p.parse_args().output,result);print(json.dumps(result,indent=2))
