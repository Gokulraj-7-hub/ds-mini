import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
from cryptography.fernet import Fernet
import hashlib
import base64
import os


# ---------------------- CRYPTOGRAPHY HELPER ----------------------

def derive_key(password: str) -> bytes:
    """
    Derives a 32-byte Fernet key from a password using SHA-256 hashing.
    """
    hashed = hashlib.sha256(password.encode()).digest()
    return base64.urlsafe_b64encode(hashed)


# ---------------------- MAIN APP CLASS ----------------------

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔐 Secure LSB Encryptor — CYBER LIGHT MODE")
        self.root.geometry("700x750")
        self.root.configure(bg="#F9FAFB")

        # --- COLOR THEME (Cyber Light) ---
        self.bg_color = "#F9FAFB"
        self.accent = "#00ADB5"
        self.text_dark = "#222831"
        self.success = "#00C853"
        self.error = "#D32F2F"
        self.button_bg = "#00ADB5"
        self.button_fg = "#FFFFFF"

        # --- HEADER ---
        tk.Label(
            root,
            text="CYBER LIGHT — SECURE LSB STEGANOGRAPHY TOOL",
            font=("Consolas", 14, "bold"),
            bg=self.bg_color,
            fg=self.accent
        ).pack(pady=20)

        # --- PASSWORD ENTRY ---
        tk.Label(root, text="Enter Password Key:", bg=self.bg_color, fg=self.text_dark, font=("Consolas", 11, "bold")).pack()
        self.password_entry = tk.Entry(root, show="*", width=40, font=("Consolas", 11))
        self.password_entry.pack(pady=8, ipady=5)

        # Toggle Password Button
        self.show_pass = False
        self.toggle_btn = tk.Button(root, text="👁 Show", command=self.toggle_password,
                                    bg="#E0E0E0", fg=self.text_dark, relief="flat", cursor="hand2")
        self.toggle_btn.pack(pady=(0, 20))

        # --- MESSAGE ENTRY ---
        tk.Label(root, text="Secret Message:", bg=self.bg_color, fg=self.text_dark, font=("Consolas", 11, "bold")).pack()
        self.message_entry = tk.Text(root, width=65, height=6, font=("Consolas", 10), bd=2, relief="solid")
        self.message_entry.pack(pady=10)

        # --- BUTTONS ---
        self.create_button("🔒 Encode Message", self.encode_message, self.button_bg, self.button_fg, self.success)
        self.create_button("🔓 Decode Message", self.decode_message, "#007BFF", "#FFFFFF", "#2196F3")
        self.create_button("🧹 Clear Fields", self.clear_fields, "#FF9800", "#FFFFFF", "#FB8C00")
        self.create_button("❌ Exit", self.root.quit, "#E53935", "#FFFFFF", "#C62828")

        # --- STATUS BOX ---
        tk.Label(root, text="System Log:", bg=self.bg_color, fg=self.text_dark, font=("Consolas", 11, "bold")).pack(pady=10)
        self.status_box = tk.Text(root, width=65, height=6, font=("Consolas", 9), bd=2, relief="solid", fg="#333", bg="#FAFAFA")
        self.status_box.pack(pady=5)

    # ---------------------- UTILITIES ----------------------

    def create_button(self, text, command, bg, fg, active_bg):
        btn = tk.Button(
            self.root,
            text=text,
            command=command,
            font=("Consolas", 11, "bold"),
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground="#FFF",
            relief="flat",
            cursor="hand2",
            width=25,
            height=2
        )
        btn.pack(pady=8)
        btn.bind("<Enter>", lambda e: btn.config(bg=active_bg))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))

    def toggle_password(self):
        if self.show_pass:
            self.password_entry.config(show="*")
            self.toggle_btn.config(text="👁 Show")
        else:
            self.password_entry.config(show="")
            self.toggle_btn.config(text="🙈 Hide")
        self.show_pass = not self.show_pass

    def update_status(self, text, color="#333"):
        self.status_box.delete(1.0, tk.END)
        self.status_box.insert(tk.END, text)
        self.status_box.config(fg=color)
        self.status_box.see(tk.END)

    def clear_fields(self):
        self.password_entry.delete(0, tk.END)
        self.message_entry.delete("1.0", tk.END)
        self.update_status("Cleared all fields.")

    # ---------------------- ENCODING ----------------------

    def encode_message(self):
        message = self.message_entry.get("1.0", tk.END).strip()
        password = self.password_entry.get().strip()

        if not message or not password:
            messagebox.showwarning("Warning", "Message and Password are required!")
            return

        img_path = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=[
                ("All Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("PNG Files", "*.png"),
                ("JPEG Files", "*.jpg *.jpeg"),
                ("Bitmap Files", "*.bmp"),
                ("All Files", "*.*")
            ]
        )

        if not img_path:
            return

        try:
            key = derive_key(password)
            f = Fernet(key)
            encrypted_msg = f.encrypt(message.encode())

            img = Image.open(img_path)
            encoded = img.copy()
            width, height = img.size
            index = 0

            binary_msg = ''.join(format(byte, '08b') for byte in encrypted_msg)
            binary_msg += '1111111111111110'  # EOF marker

            for y in range(height):
                for x in range(width):
                    if index < len(binary_msg):
                        r, g, b = img.getpixel((x, y))
                        r = (r & ~1) | int(binary_msg[index])
                        encoded.putpixel((x, y), (r, g, b))
                        index += 1
                    else:
                        break

            save_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG Image", "*.png")],
                title="Save Encoded Image"
            )
            if save_path:
                encoded.save(save_path)
                self.update_status(f"Message encoded and saved as:\n{os.path.basename(save_path)}", self.success)
                messagebox.showinfo("Success", f"Encoded file saved:\n{save_path}")
        except Exception as e:
            self.update_status(f"Encoding Error: {e}", self.error)

    # ---------------------- DECODING ----------------------

    def decode_message(self):
        password = self.password_entry.get().strip()
        if not password:
            messagebox.showwarning("Warning", "Password is required!")
            return

        img_path = filedialog.askopenfilename(
            title="Select Encoded Image File",
            filetypes=[
                ("All Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("PNG Files", "*.png"),
                ("JPEG Files", "*.jpg *.jpeg"),
                ("Bitmap Files", "*.bmp"),
                ("All Files", "*.*")
            ]
        )

        if not img_path:
            return

        try:
            img = Image.open(img_path)
            binary_data = ""
            for pixel in img.getdata():
                r, g, b = pixel
                binary_data += str(r & 1)
                if binary_data.endswith("1111111111111110"):
                    break

            binary_data = binary_data[:-16]
            all_bytes = [binary_data[i:i+8] for i in range(0, len(binary_data), 8)]
            encrypted_data = bytes([int(b, 2) for b in all_bytes])

            key = derive_key(password)
            f = Fernet(key)
            decrypted_message = f.decrypt(encrypted_data).decode()

            self.message_entry.delete("1.0", tk.END)
            self.message_entry.insert(tk.END, decrypted_message)
            self.update_status("Message successfully decoded and displayed.", self.success)
        except Exception as e:
            self.update_status(f"Decoding Error: {e}", self.error)
            messagebox.showerror("Error", "Failed to decode message.\nEnsure correct image and password.")

# ---------------------- MAIN ----------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = SteganographyApp(root)
    root.mainloop()

