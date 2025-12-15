import yaml


class Config:
    def __init__(self, filepath="config.yaml"):
        self._filepath = filepath
        self._config = {}
        self._parse()

    def _parse(self):
        try:
            with open(self._filepath, "r") as f:
                self._config = yaml.safe_load(f)
        except FileNotFoundError:
            pass
        
    def _save(self):
        with open(self._filepath, "w") as f:
            yaml.dump(self._config, f)

    @property
    def scanner_name(self):
        try:
            return self._config["scanner"]["name"]
        except KeyError:
            pass

    @scanner_name.setter
    def scanner_name(self, name):
        if "scanner" not in self._config:
            self._config["scanner"] = {}
        self._config["scanner"]["name"] = name
        self._save()

    @property
    def dpi(self):
        try:
            return self._config["scanner"]["dpi"]
        except KeyError:
            return 200


if __name__ == "__main__":
    config = Config()
    print(config.scanner_name)
