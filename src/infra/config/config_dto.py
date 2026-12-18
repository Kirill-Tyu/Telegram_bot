import typing

from pydantic import BaseModel, Field
from qstd_config.utils import resolve_config_path

from src.infra.config.project_metadata import root_dir

if typing.TYPE_CHECKING:
    from pydantic.main import IncEx


START_WITH_SLASH_REGEX = "^/.*"


class TestMode(BaseModel):
    enabled: bool


class Config(BaseModel):
    class Project(BaseModel):
        name: str
        version: str
        service: str

    class Logger(BaseModel):
        level: str
        mode: str

    class Database(BaseModel):
        class Postgres(BaseModel, frozen=True):
            username: str
            password: str
            db: str
            host: str
            port: int
            uri: str
            pool_size: int
            max_overflow: int

            def __init__(
                self,
                username: str,
                password: str,
                db: str,
                host: str,
                port: str,
                **kwargs,
            ):
                super().__init__(
                    username=username,
                    password=password,
                    db=db,
                    host=host,
                    port=port,
                    uri=f"postgresql+asyncpg://{username}:{password}@{host}:{port}/{db}",
                    **kwargs,
                )

        class Redis(BaseModel, frozen=True):
            host: str
            port: int
            password: str
            uri: str

            def __init__(self, host: str, port: str, password: str):
                super().__init__(
                    host=host,
                    port=port,
                    password=password,
                    uri=f"redis://default:{password}@{host}:{port}",
                )

        postgres: Postgres
        redis: Redis

    class Server(BaseModel, frozen=True):
        class HttpServer(BaseModel, frozen=True):
            host: str = Field(min_length=1)
            port: int = Field(ge=1, le=65353)
            workers: int = Field(ge=1, le=124)
            url: str

        class WsServer(BaseModel, frozen=True):
            host: str = Field(min_length=1)
            port: int = Field(ge=1, le=65353)
            url: str

        public_hosts: typing.List[str]
        user_api: HttpServer
        admin_api: HttpServer
        user_websocket: WsServer

    class Context(BaseModel):
        class User(BaseModel):
            class Session(BaseModel):
                class Cookie(BaseModel):
                    name: str
                    path: str
                    domain: str
                    same_site: str
                    max_age: int

                maximum: int
                user_cookie: Cookie
                admin_cookie: Cookie

            class Confirm(BaseModel):
                class Limits(BaseModel):
                    user_send_per_day: int
                    ip_per_day: int

                limits: Limits
                send_interval_minutes: int
                code_lifetime_hours: int
                url: str

            session: Session
            confirm_email: Confirm
            forgot_password: Confirm

        user: User

    class Static(BaseModel):
        base_url: str

        class _FileTypes(BaseModel):
            ICON: str
            PHOTO: str

        class Paths(_FileTypes):
            base: str = Field(pattern=START_WITH_SLASH_REGEX)

            def __init__(self, base: str, **kwargs: str):
                for key in kwargs.keys():
                    if key == "base":
                        continue
                    if kwargs[key].startswith("/"):
                        raise ValueError(f"File type {key} path must not start with /")
                base = resolve_config_path(base, root_dir).as_posix()
                for key in kwargs.keys():
                    kwargs[key] = resolve_config_path(kwargs[key], base).as_posix()
                super().__init__(base=base, **kwargs)

        paths: Paths
        urls: _FileTypes

    class DBUser(BaseModel):
        username: str
        password: str
        scopes: str = "SELECT"
        pg_monitor: bool = False

    project: Project
    logger: Logger
    database: Database
    server: Server
    context: Context
    static: Static
    db_users: typing.List[DBUser] = []
    mode: str
    root_dir: str = root_dir

    @property
    def is_production(self):
        return self.mode == "production"

    def dict(
        self,
        *,
        include: "IncEx" = None,
        exclude: "IncEx" = None,
        by_alias: bool = False,
        exclude_unset: bool = False,
        exclude_defaults: bool = False,
        exclude_none: bool = False,
    ):
        value = super().model_dump(
            include=include,
            exclude=exclude,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
        )
        value["is_production"] = self.is_production
        return value
