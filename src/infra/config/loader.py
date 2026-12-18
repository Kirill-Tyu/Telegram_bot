from qstd_config import ConfigManager

from src.infra.config.config_dto import Config
from src.infra.config.project_metadata import project_metadata, root_dir
from src.infra.config.prepare import prepare

manager = ConfigManager(
    Config,
    project_name=project_metadata['name'],
    config_paths=['./config/default.yaml'],
    default_config_values={'project': project_metadata},
    root_config_path=root_dir,
    pre_validation_hook=prepare,
)

config: Config = manager.load_config_model()
