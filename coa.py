import tkinter as tk

# === VALID GIF IMAGES (Base64) ===
cpu_icon_b64 = "R0lGODlhIAAgAPAAAP///wAAACH5BAAAAAAALAAAAAAgACAAAAIhjI+py+0Po5y02ouzPgUAOw=="
memory_icon_b64 = "R0lGODlhIAAgAPAAAMzMzAAAACH5BAAAAAAALAAAAAAgACAAAAIhjI+py+0Po5y02ouzPgUAOw=="
arrow_icon_b64 = "R0lGODlhIAAgAPAAAOjo6AAAACH5BAAAAAAALAAAAAAgACAAAAIhjI+py+0Po5y02ouzPgUAOw=="


def load_image(b64_string):
    return tk.PhotoImage(data=b64_string)


class CPUSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive CPU Fetch–Decode–Execute Simulator")
        self.root.geometry("900x600")
        self.root.config(bg="#161a23")

        # CPU State
        self.PC = 0
        self.ACC = 0
        self.IR = None
        self.stage = None  # FETCH → DECODE → EXECUTE
        self.running = False  # set True when simulation starts

        # Program Instructions
        self.instructions = {
            0: ("LOAD", 10),
            1: ("ADD", 11),
            2: ("STORE", 12),
            3: ("HALT", None)
        }

        # Memory Values
        self.memory = {10: 5, 11: 3, 12: 0}

        # Load GIF Images
        self.cpu_image = load_image(cpu_icon_b64)
        self.memory_image = load_image(memory_icon_b64)
        self.arrow_image = load_image(arrow_icon_b64)

        self.build_ui()
        self.refresh_memory()
        self.update_labels()

    # -------------------------------------------------------
    # UI LAYOUT
    # -------------------------------------------------------
    def build_ui(self):
        tk.Label(
            self.root, text="Interactive CPU Simulation",
            font=("Segoe UI", 22, "bold"),
            bg="#161a23", fg="white"
        ).pack(pady=10)

        # CPU + Arrow + Memory Row
        top_row = tk.Frame(self.root, bg="#161a23")
        top_row.pack(pady=5)

        # CPU BOX
        cpu_frame = tk.LabelFrame(
            top_row, text="CPU",
            bg="#1e2230", fg="white",
            font=("Segoe UI", 11, "bold")
        )
        cpu_frame.pack(side="left", padx=20)

        tk.Label(cpu_frame, image=self.cpu_image, bg="#1e2230").pack(pady=5)

        self.pc_label = tk.Label(cpu_frame, text="PC: 0", font=("Consolas", 12), bg="#1e2230", fg="#00eaff")
        self.pc_label.pack(anchor="w")

        self.ir_label = tk.Label(cpu_frame, text="IR: None", font=("Consolas", 12), bg="#1e2230", fg="#ffdd57")
        self.ir_label.pack(anchor="w")

        self.acc_label = tk.Label(cpu_frame, text="ACC: 0", font=("Consolas", 12), bg="#1e2230", fg="#7dff7d")
        self.acc_label.pack(anchor="w")

        self.stage_label = tk.Label(cpu_frame, text="Stage: -", font=("Segoe UI", 11, "bold"), bg="#1e2230", fg="white")
        self.stage_label.pack(pady=5)

        # ARROW
        tk.Label(top_row, image=self.arrow_image, bg="#161a23").pack(side="left", padx=10)

        # MEMORY BOX
        mem_frame = tk.LabelFrame(top_row, text="Memory", bg="#1e2230", fg="white")
        mem_frame.pack(side="left", padx=20)

        tk.Label(mem_frame, image=self.memory_image, bg="#1e2230").pack(pady=5)

        self.memory_box = tk.Text(mem_frame, width=25, height=8, bg="#0e111a", fg="white", font=("Consolas", 11))
        self.memory_box.pack(padx=8, pady=5)

        # LOG BOX
        tk.Label(
            self.root, text="Execution Log",
            bg="#161a23", fg="white", font=("Segoe UI", 12, "bold")
        ).pack()

        self.log = tk.Text(self.root, width=110, height=12, bg="#0e111a", fg="white", font=("Consolas", 10))
        self.log.pack(pady=10)

        # BUTTONS — INTERACTIVE ONLY
        button_row = tk.Frame(self.root, bg="#161a23")
        button_row.pack()

        tk.Button(
            button_row, text="▶ Start Simulation",
            width=14, bg="#00b894", fg="white", font=("Segoe UI", 11, "bold"),
            command=self.start_interactive
        ).pack(side="left", padx=10)

        tk.Button(
            button_row, text="⏭ NEXT STEP",
            width=12, bg="#0984e3", fg="white", font=("Segoe UI", 11, "bold"),
            command=self.next_step
        ).pack(side="left", padx=10)

        tk.Button(
            button_row, text="↺ Reset",
            width=10, bg="#d63031", fg="white", font=("Segoe UI", 11, "bold"),
            command=self.reset
        ).pack(side="left", padx=10)

    # -------------------------------------------------------
    # Helper Methods
    # -------------------------------------------------------
    def refresh_memory(self):
        self.memory_box.delete("1.0", "end")
        for addr in sorted(self.memory.keys()):
            self.memory_box.insert("end", f"[{addr}] = {self.memory[addr]}\n")

    def log_msg(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def update_labels(self):
        self.pc_label.config(text=f"PC: {self.PC}")
        self.acc_label.config(text=f"ACC: {self.ACC}")
        self.ir_label.config(text=f"IR: {self.IR}")
        self.stage_label.config(text=f"Stage: {self.stage}")

    # -------------------------------------------------------
    # Simulation Logic (Interactive)
    # -------------------------------------------------------
    def start_interactive(self):
        self.reset()
        self.running = True
        self.stage = "FETCH"
        self.log_msg("=== Simulation Started (Interactive Mode) ===")
        self.update_labels()

    def next_step(self):
        if not self.running:
            self.log_msg("Press Start first!")
            return

        if self.stage == "FETCH":
            self.fetch()
            self.stage = "DECODE"

        elif self.stage == "DECODE":
            self.decode()
            self.stage = "EXECUTE"

        elif self.stage == "EXECUTE":
            if not self.execute():
                return
            self.stage = "FETCH"

        self.update_labels()

    # ------------------ FETCH -------------------
    def fetch(self):
        self.log_msg(f"\nFETCH: PC = {self.PC}")
        self.IR = self.instructions[self.PC]
        self.log_msg(f"IR Loaded = {self.IR}")
        self.PC += 1

    # ------------------ DECODE -------------------
    def decode(self):
        opcode, operand = self.IR
        self.log_msg(f"DECODE: OPCODE = {opcode}, OPERAND = {operand}")

    # ------------------ EXECUTE -------------------
    def execute(self):
        opcode, operand = self.IR
        self.log_msg("EXECUTE:")

        if opcode == "LOAD":
            self.ACC = self.memory[operand]
            self.log_msg(f"ACC = {self.ACC}")

        elif opcode == "ADD":
            self.ACC += self.memory[operand]
            self.log_msg(f"ACC = {self.ACC}")

        elif opcode == "STORE":
            self.memory[operand] = self.ACC
            self.refresh_memory()
            self.log_msg(f"Stored ACC → memory[{operand}] = {self.ACC}")

        elif opcode == "HALT":
            self.log_msg("HALT → Simulation Stopped.")
            self.running = False
            return False

        return True

    # ------------------ RESET --------------------
    def reset(self):
        self.PC = 0
        self.ACC = 0
        self.IR = None
        self.stage = None
        self.running = False
        self.memory = {10: 5, 11: 3, 12: 0}

        self.log.delete("1.0", "end")
        self.log_msg("=== Simulation Reset ===")
        self.refresh_memory()
        self.update_labels()


# ------------------ RUN APP --------------------
root = tk.Tk()
app = CPUSimulatorGUI(root)
root.mainloop()
