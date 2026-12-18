from src.infra.config.loader import config

if __name__ == '__main__':
    print(config.static)
    print(config.server.public_hosts)
    pass