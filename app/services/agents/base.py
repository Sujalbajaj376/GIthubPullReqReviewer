class Agent:
    def __init__(self, name: str):
        self.name = name

    async def analyze(self, file_obj: dict):
        raise NotImplementedError
