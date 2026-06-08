import os
import threading
from tkinter import *
from tkinter import ttk, filedialog, messagebox
from PIL import Image

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    ROOT_CLASS = TkinterDnD.Tk
    DRAG_DROP_AVAILABLE = True
except ImportError:
    ROOT_CLASS = Tk
    DRAG_DROP_AVAILABLE = False


class ImageCompressor:

    def __init__(self, root):
        self.root = root
        self.root.title("Compresseur d'images")
        self.root.geometry("800x600")

        self.files = []

        Label(root, text="Compresseur d'images", font=("Arial", 18, "bold")).pack(pady=10)

        self.drop_frame = Frame(root, bd=2, relief="groove", height=120)
        self.drop_frame.pack(fill="x", padx=10, pady=10)

        self.drop_label = Label(
            self.drop_frame,
            text="Glissez-déposez vos images ici\nou cliquez sur 'Ajouter des images'",
            font=("Arial", 12)
        )
        self.drop_label.pack(expand=True)

        if DRAG_DROP_AVAILABLE:
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind("<<Drop>>", self.drop_files)

        Button(
            root,
            text="Ajouter des images",
            command=self.select_files
        ).pack(pady=5)

        Label(root, text="Qualité de compression").pack()

        self.quality = IntVar(value=70)

        Scale(
            root,
            from_=1,
            to=100,
            orient=HORIZONTAL,
            variable=self.quality,
            length=300
        ).pack()

        self.listbox = Listbox(root)
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.progress = ttk.Progressbar(root, mode="determinate")
        self.progress.pack(fill="x", padx=10, pady=5)

        Button(
            root,
            text="Compresser les images",
            command=self.start_compression,
            bg="lightgreen"
        ).pack(pady=10)

    def select_files(self):
        files = filedialog.askopenfilenames(
            filetypes=[
                ("Images", "*.jpg *.jpeg *.png *.webp")
            ]
        )

        for f in files:
            if f not in self.files:
                self.files.append(f)
                self.listbox.insert(END, f)

    def drop_files(self, event):
        files = self.root.tk.splitlist(event.data)

        for f in files:
            if f not in self.files:
                self.files.append(f)
                self.listbox.insert(END, f)

    def start_compression(self):

        if not self.files:
            messagebox.showwarning(
                "Attention",
                "Ajoutez au moins une image."
            )
            return

        threading.Thread(
            target=self.compress_images,
            daemon=True
        ).start()

    def compress_images(self):

        total = len(self.files)

        for i, file_path in enumerate(self.files):

            try:

                output_dir = os.path.join(
                    os.path.dirname(file_path),
                    "compressed"
                )

                os.makedirs(output_dir, exist_ok=True)

                output_file = os.path.join(
                    output_dir,
                    os.path.basename(file_path)
                )

                with Image.open(file_path) as img:

                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")

                    img.save(
                        output_file,
                        optimize=True,
                        quality=self.quality.get()
                    )

            except Exception as e:
                print(e)

            progress = ((i + 1) / total) * 100
            self.progress["value"] = progress

        messagebox.showinfo(
            "Terminé",
            "Compression terminée !"
        )


if __name__ == "__main__":

    root = ROOT_CLASS()
    app = ImageCompressor(root)

    if not DRAG_DROP_AVAILABLE:
        messagebox.showinfo(
            "Information",
            "Pour activer le drag & drop :\n\npip install tkinterdnd2"
        )

    root.mainloop()
