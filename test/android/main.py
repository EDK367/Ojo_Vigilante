# main.py
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

class MyLayout(BoxLayout):
    def __init__(self, **kwargs):
        super(MyLayout, self).__init__(**kwargs)
        
        self.label = Label(text="¡Hola, Kivy!", font_size='24sp')
        self.button = Button(text="Presiona aquí", font_size='24sp')
        
        self.button.bind(on_press=self.on_button_press)

        self.add_widget(self.label)
        self.add_widget(self.button)

    def on_button_press(self, instance):
        self.label.text = "¡Botón presionado!"

class MyApp(App):
    def build(self):
        return MyLayout()

if __name__ == "__main__":
    MyApp().run()
