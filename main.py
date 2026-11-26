"""Noway 2026 - Télécommande Android OSC pour IA-RotationOSC"""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
import threading
import socket
from pythonosc import dispatcher, osc_server, udp_client


def obtenir_ip_locale():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip_locale = s.getsockname()[0]
    except Exception:
        ip_locale = "127.0.0.1"
    finally:
        s.close()
    return ip_locale


class IpadView(BoxLayout):
    PORT_ROT = 3004
    PYTHON_PORT = 3008

    def __init__(self, **kwargs):
        super(IpadView, self).__init__(**kwargs)
        self.ip_python = self.intxt_adresseipMS.text.strip()
        self.client = udp_client.SimpleUDPClient(self.ip_python, self.PORT_ROT)
        self.txt_adresseipad1.text = f"Tel: {obtenir_ip_locale()}"

        disp = dispatcher.Dispatcher()
        disp.map("*", self.message_handler)
        server = osc_server.ThreadingOSCUDPServer(("0.0.0.0", self.PYTHON_PORT), disp)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()

        self.client.send_message("/ipadip", obtenir_ip_locale())

    def action_ip(self):
        self.bouton_ip.background_color = "#cd5c5c"
        self.ip_python = self.intxt_adresseipMS.text.strip()
        self.client = udp_client.SimpleUDPClient(self.ip_python, self.PORT_ROT)
        self.client.send_message("/ipadip", obtenir_ip_locale())

    def envoyer_cmd(self, adresse, valeur):
        try:
            self.client.send_message(adresse, valeur)
        except Exception as e:
            print("Erreur OSC:", e)

    def action_clic1(self): self.envoyer_cmd("/rot1", "rot1-go")
    def action_clic2(self): self.envoyer_cmd("/rot1", "rot1-stop")
    def action_clic3(self): self.envoyer_cmd("/rot2", "rot2-go")
    def action_clic4(self): self.envoyer_cmd("/rot2", "rot2-stop")
    def action_clic5(self): self.envoyer_cmd("/rot3", "rot3-go")
    def action_clic6(self): self.envoyer_cmd("/rot3", "rot3-stop")
    def action_clic7(self): self.envoyer_cmd("/vitesse", "moins")
    def action_clic8(self): self.envoyer_cmd("/vitesse", "plus")

    def message_handler(self, address, *args):
        val = args[0] if args else None
        Clock.schedule_once(lambda dt: self._maj_ui_osc(address, val))

    def _maj_ui_osc(self, address, val):
        coul_on = "#cd5c5c"
        coul_off = "#568203"
        correspondances = {
            "/rot1": self.bouton1,
            "/rot2": self.bouton3,
            "/rot3": self.bouton5,
            "/chase/1": self.btn_chase1_go,
            "/chase/2": self.btn_chase2_go,
            "/sync/1": self.btn_sync1_go,
            "/sync/2": self.btn_sync2_go,
            "/sync/3": self.btn_sync3_go,
            "/sync/4": self.btn_sync4_go,
            "/hyb/1": self.btn_hyb1_go,
            "/hyb/2": self.btn_hyb2_go,
            "/hyb/3": self.btn_hyb3_go,
            "/hyb/4": self.btn_hyb4_go,
        }
        if address in correspondances:
            correspondances[address].background_color = coul_on if val == 1 else coul_off
        elif address == "/vitesse":
            self.txt_vitesse.text = f"Vit: {val}"
        elif address == "/ipadip":
            self.txt_adresseipad2.text = f"OK: {val}"
        elif address == "/pythonip" and val == self.ip_python:
            self.bouton_ip.background_color = "#568203"


class TelecoIpadApp(App):
    def build(self):
        self.title = "RotationOSC Android"
        return IpadView()


if __name__ == "__main__":
    TelecoIpadApp().run()
