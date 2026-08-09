import mido
import atexit
import threading
import time
from mido import Message



class Launchpad:
    def __init__(self):
        self.outport = None
        self.inport = None
        self.keypress_callback = None
        self.running = False
        self.reconnect_interval = 2
        self.rotation = 0
        self._connect_ports()

        self.watchdog_thread = threading.Thread(target=self._watchdog_loop, daemon=True)
        self.watchdog_thread.start()
        self.C_OFF = 0
        self.C_DIM_RED = 1  # 21 0 0
        self.C_RED = 3  # 63 0 0
        self.C_DIM_GREEN = 16  # 0 21 0
        self.C_GREEN = 48  # 0 63 0
        self.C_DIM_YELLOW = 17  # 21 21 0
        self.C_YELLOW = 51  # 63 63 0
        self.C_ORANGE = 35  # 63 42 0

        atexit.register(self.cleanup)

    def Rotate(self, rotation):
        if rotation not in (0, 1, 2, 3):
            raise ValueError("Rotation must be 0, 1, 2, or 3.")
        self.rotation = rotation

    def _rotate_coords(self, x, y):
        if x == 8 or y == 8:
            return x, y

        if self.rotation == 0:
            return x, y
        elif self.rotation == 1:
            return 7 - y, x
        elif self.rotation == 2:
            return 7 - x, 7 - y
        elif self.rotation == 3:
            return y, 7 - x

    def _rotate_coords_inverse(self, x, y):
        if x == 8 or y == 8:
            return x, y

        if self.rotation == 0:
            return x, y
        elif self.rotation == 1:
            return y, 7 - x
        elif self.rotation == 2:
            return 7 - x, 7 - y
        elif self.rotation == 3:
            return 7 - y, x

    def _watchdog_loop(self):
        while True:
            time.sleep(self.reconnect_interval)
            if not self._is_port_alive():
                print("Detected Launchpad disconnect. Attempting to reconnect...")
                self._handle_disconnect()

    def _is_port_alive(self):
        available_outports = mido.get_output_names()
        available_inports = mido.get_input_names()
        return (
                self.outport and self.outport.name in available_outports and
                self.inport and self.inport.name in available_inports
        )

    def _connect_ports(self):
        while True:
            try:
                outport_name, inport_name = self.get_launchpad_ports()
                self.outport = mido.open_output(outport_name)
                self.inport = mido.open_input(inport_name)
                print(f"Connected to Launchpad: OUT='{outport_name}', IN='{inport_name}'")
                break
            except Exception:
                print("Launchpad connection failed. Retrying...")
                time.sleep(self.reconnect_interval)

    def get_launchpad_ports(self):
        outport = None
        inport = None
        for port in mido.get_output_names():
            if "Launchpad" in port:
                outport = port
        for port in mido.get_input_names():
            if "Launchpad" in port:
                inport = port
        if not outport or not inport:
            raise Exception("Launchpad not found.")
        return outport, inport

    def Light(self, x, y, vel):
        if not (0 <= x <= 8 and 0 <= y <= 8 and 0 <= vel <= 127):
            raise ValueError("Invalid input.")
        if x == 8 and y == 8:
            return

        x_rot, y_rot = self._rotate_coords(x, y)

        try:
            if y_rot == 8:
                control = 104 + x_rot
                self.outport.send(Message('control_change', control=control, value=vel))
            else:
                note = y_rot * 16 + x_rot
                self.outport.send(Message('note_on', note=note, velocity=vel))
        except Exception:
            print("Sending message failed. Reconnecting...")
            self._reconnect()

    def note_to_coords(self, note):
        return note % 16, note // 16

    def start_listening(self, callback):
        if not callable(callback):
            raise ValueError("Callback must be callable.")
        self.keypress_callback = callback
        self.running = True
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def _listen_loop(self):
        while True:
            if not self.running:
                time.sleep(0.1)
                continue
            try:
                for msg in self.inport:
                    if not self.running:
                        break

                    if msg.type == 'note_on':
                        x, y = self.note_to_coords(msg.note)
                        x_rot, y_rot = self._rotate_coords_inverse(x, y)
                        if self.keypress_callback:
                            self.keypress_callback(x_rot, y_rot, msg.velocity)

                    elif msg.type == 'control_change' and 104 <= msg.control <= 111:
                        x = msg.control - 104
                        y = 8
                        x_rot, y_rot = self._rotate_coords_inverse(x, y)
                        if self.keypress_callback:
                            self.keypress_callback(x_rot, y_rot, msg.value)

            except Exception as e:
                print(f"MIDI input error: {e}")
                print("Attempting to reconnect...")
                self._handle_disconnect()

    def _handle_disconnect(self):
        self.running = False
        self.cleanup()
        while True:
            try:
                self._connect_ports()
                print("Reconnected to Launchpad.")
                self.running = True
                if self.keypress_callback:
                    threading.Thread(target=self._listen_loop, daemon=True).start()
                break
            except Exception as e:
                print("Reconnect failed. Retrying...")
                time.sleep(self.reconnect_interval)

    def _reconnect(self):
        self.cleanup()
        time.sleep(self.reconnect_interval)
        self._connect_ports()

    def stop_listening(self):
        self.running = False

    def cleanup(self):
        self.stop_listening()
        if self.outport:
            try:
                self.outport.close()
            except:
                pass
        if self.inport:
            try:
                self.inport.close()
            except:
                pass