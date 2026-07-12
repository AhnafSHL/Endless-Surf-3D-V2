class InputState:
    def __init__(self):
        self.left = False
        self.right = False
        self.accelerate = False

    def reset(self):
        self.left = False
        self.right = False
        self.accelerate = False