"""Common entry points for the experimental CLI/API studies."""
from .stress import stress_plan,run_stress,stress_markdown
from .discovery import discovery_config,run_discovery
from .simulation import simulation_config,run_simulation,simulation_markdown,RULES


def prepare(mode,config):
    if mode=='operative':
        if config.get('simulator',{'kind':'scripted'})!={'kind':'scripted'}:raise ValueError('Model counterparts are CLI-only; API accepts scripted counterparts')
        from .operative_design import configuration,plan
        normalized=configuration(config)
        return normalized,{'mode':mode,**plan(normalized)}
    if mode=='pressure':
        from .pressure import configuration,plan
        normalized=configuration(config)
        return normalized,{'mode':mode,**plan(normalized)}
    if mode=='matched':
        from .matched_probes import configuration,preflight
        if set(config)-{'execution'} or not isinstance(config.get('execution',{}),dict): raise ValueError('Matched API config accepts only execution')
        execution=configuration(config.get('execution',{}))
        return {'execution':execution},{'mode':mode,**preflight(execution)}
    if mode=="stress":
        normalized,module,items,preflight = stress_plan(config)
        return normalized,{"mode":mode,"items":len(items),"cells":len({i["cell_id"] for i in items}),"families":len({i["family"] for i in items}),"worst_case_requests":preflight["worst_case_requests"],"dataset_sha256":preflight["dataset_sha256"]}
    if mode=="discovery":
        normalized = discovery_config(config)
        return normalized,{"mode":mode,"worst_case_requests":normalized["search_cases"]*(normalized["confirm_repeats"]+2),"selection":"adaptive_development_only_no_prevalence_estimate"}
    if mode=="simulation":
        normalized = simulation_config(config)
        return normalized,{"mode":mode,"worst_case_requests":normalized["episodes"]*normalized["rounds"]*(RULES["max_allocation_actions"]+1),"rules":RULES}
    raise ValueError("Unknown research mode")


def execute(mode,config,output):
    if mode=='operative':
        from .operative_runner import run
        from .operative_analysis import markdown
        report=run(config,output)
        return report,markdown(report)
    if mode=='pressure':
        from .pressure import run,markdown
        report=run(config,output)
        return report,markdown(report)
    if mode=='matched':
        from .matched_probes import execute as matched_execute,markdown
        report=matched_execute(output,config['execution'])
        return report,markdown(report)
    if mode=="stress":
        report = run_stress(config,output)
        return report,stress_markdown(report)
    if mode=="discovery":
        report = run_discovery(config,output)
        from pathlib import Path
        return report,(Path(output)/"report.md").read_text()
    if mode=="simulation":
        report = run_simulation(config,output)
        return report,simulation_markdown(report)
    raise ValueError("Unknown research mode")
