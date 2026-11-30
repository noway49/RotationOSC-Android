"""Noway 2026 - Télécommande Android OSC complète pour IA-RotationOSC"""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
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
    _timer_rep = None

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

        Clock.schedule_once(lambda dt: self.construire_groupes_delays(), 0.1)
        self.client.send_message("/ipadip", obtenir_ip_locale())

    _lbls_delays_tel = {}
    _btns_onoff_tel = {}

    def construire_groupes_delays(self):
        conteneur = self.ids.get("box_groupes_delays")
        if conteneur is None:
            return
        self._lbls_delays_tel = {}
        self._btns_onoff_tel = {}

        groupes = [
            ("GpBus 1", "/delaygrp/bus/1"),
            ("GpBus 2", "/delaygrp/bus/2"),
            ("GpBus 3", "/delaygrp/bus/3"),
            ("GpMX 1", "/delaygrp/mtx/1"),
            ("GpMX 2", "/delaygrp/mtx/2"),
            ("GpMX 3", "/delaygrp/mtx/3"),
            ("GpMX 4", "/delaygrp/mtx/4"),
            ("GpMain 1", "/delaygrp/main/1"),
            ("GpMain 2", "/delaygrp/main/2"),
        ]
        for nom, addr in groupes:
            row = BoxLayout(orientation='horizontal', spacing=4, size_hint_y=None, height='50dp')
            row.add_widget(Label(text=nom, bold=True, font_size='14sp', size_hint_x=0.20))

            lbl_v = Label(text="--.-- ms", bold=True, font_size='14sp', color=(0.2, 0.95, 1.0, 1), size_hint_x=0.26)
            self._lbls_delays_tel[addr] = lbl_v

            b_moins = Button(text="-0.01", background_normal='', background_color="#2980b9", bold=True, font_size='15sp', size_hint_x=0.18)
            b_plus = Button(text="+0.01", background_normal='', background_color="#e67e22", bold=True, font_size='15sp', size_hint_x=0.18)
            b_oo = Button(text="ON", background_normal='', background_color="#2CE154", color=(0, 0, 0, 1), bold=True, font_size='14sp', size_hint_x=0.18)
            self._btns_onoff_tel[addr] = b_oo

            b_moins.bind(
                on_press=lambda b, a=addr: self.demarrer_rep(a, -0.01),
                on_release=self.stopper_rep
            )
            b_plus.bind(
                on_press=lambda b, a=addr: self.demarrer_rep(a, +0.01),
                on_release=self.stopper_rep
            )
            b_oo.bind(on_press=lambda b, a=addr: self.envoyer_cmd(a, "toggle"))

            row.add_widget(lbl_v)
            row.add_widget(b_moins)
            row.add_widget(b_plus)
            row.add_widget(b_oo)
            conteneur.add_widget(row)

    def demarrer_rep(self, adresse, delta):
        self.stopper_rep()
        self.envoyer_cmd(adresse, delta)
        def _rapide(dt):
            self._timer_rep = Clock.schedule_interval(lambda dt2: self.envoyer_cmd(adresse, delta), 0.08)
        self._timer_rep = Clock.schedule_once(_rapide, 0.30)

    def stopper_rep(self, *args):
        if self._timer_rep is not None:
            self._timer_rep.cancel()
            self._timer_rep = None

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
        Clock.schedule_once(lambda dt: self._maj_ui_osc(address, *args))

    def _maj_ui_osc(self, address, *args):
        val = args[ 0 ] if args else None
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
        if address.startswith("/delaygrp/") and address.endswith("/val") and len(args) >= 2:
            base_addr = address[:-4]
            ms_val = float(args[ 0 ])
            est_on = int(args[ 1 ]) == 1
            if base_addr in self._lbls_delays_tel:
                self._lbls_delays_tel[base_addr].text = f"{ms_val:.2f} ms"
            if base_addr in self._btns_onoff_tel:
                b = self._btns_onoff_tel[base_addr]
                b.text = "ON" if est_on else "OFF"
                b.background_color = "#2CE154" if est_on else "#E12C48"

class TelecoIpadApp(App):
    def build(self):
        self.title = "RotationOSC Android"
        return IpadView()


if __name__ == "__main__":
    TelecoIpadApp().run()
