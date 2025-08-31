from manim import *
class demo(Scene):
    def construct(self):
        t= Text("Hello Everyone")
        self.play(Write(t))
        self.wait(3)