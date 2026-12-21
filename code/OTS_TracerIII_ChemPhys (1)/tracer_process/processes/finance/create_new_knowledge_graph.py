
from tracer_process.knowledge_graph.orchestrate_knowledge_graph import cli_main as dkg_main


if __name__ == '__main__':
    cfg_dkg_path = r"/tracer_process/knowledge_graph/config_knowledge_graph.json"
    dkg_main(argv=["--config", cfg_dkg_path, "build"])