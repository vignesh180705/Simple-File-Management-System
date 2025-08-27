import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
import os
import shutil

class FileManagerApp:
    def __init__(self, root):
        self.directory_cache = {}                    #Cache
        self.root = root
        self.root.title("Advanced File Management System")
        self.root.geometry("1600x900")
        self.root.state('zoomed')
        self.root.configure(bg='#f0f0f0')

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TButton', font=('Helvetica', 12), padding=10)
        self.style.configure('TLabel', font=('Helvetica', 12), padding=5)

        self.create_widgets()

    def create_widgets(self):

        title_frame = tk.Frame(self.root, bg='#3498db', pady=20)
        title_frame.pack(fill='x')
        tk.Label(title_frame, text="Advanced File Management System", font=("Helvetica", 24, "bold"), fg="white", bg='#3498db').pack()

        # Main content area
        content_frame = tk.Frame(self.root, bg='#f0f0f0', padx=20, pady=20)
        content_frame.pack(fill='both', expand=True)

        # Panel for buttons
        left_panel = tk.Frame(content_frame, bg='#f0f0f0', padx=10, pady=10)
        left_panel.pack(side='left', fill='y')
        buttons = [
            ("Change Path", self.open_folder),
            ("Create File", self.create_file),
            ("Create Directory", self.create_dir),
            ("Remove Directory", self.rem_dir),
            ("Rename File/Folder", self.rename_file_folder),
            ("Delete File/Folder", self.delete_file_folder),
            ("Move File/Folder", self.move_file_folder),
            ("Read File", self.read_file),
            ("Write into File", self.write_file),
            ("Refresh Cache", self.refresh_cache),
            ("Quit", self.quit)
        ]
        
        for text, command in buttons:
            ttk.Button(left_panel, text=text, command=command, width=20).pack(pady=1)

        # Right panel for current directory and file list
        right_panel = tk.Frame(content_frame, bg='#ffffff', padx=10, pady=10)
        right_panel.pack(side='right', fill='both', expand=True)

        # Current directory display
        self.current_directory = tk.StringVar()
        self.current_directory.set(os.getcwd())
        ttk.Label(right_panel, text="Current Path:", style='TLabel').pack(anchor='w')
        ttk.Label(right_panel, textvariable=self.current_directory, style='TLabel').pack(anchor='w')

        # Frame for Treeview and Scrollbar together
        file_list_frame = tk.Frame(right_panel, bg='#ffffff')
        file_list_frame.pack(fill='both', expand=True, pady=10)

        # File list with columns
        self.file_list = ttk.Treeview(file_list_frame, columns=('Name', 'Type', 'Size'), show='headings')
        self.file_list.heading('Name', text='Name')
        self.file_list.heading('Type', text='Type')
        self.file_list.heading('Size', text='Size')
        self.file_list.pack(side="left", fill='both', expand=True)

        # Scrollbar
        scrollbar = tk.Scrollbar(file_list_frame, orient='vertical', command=self.file_list.yview)
        scrollbar.pack(side="right", fill="y")
        self.file_list.config(yscrollcommand=scrollbar.set)

        self.refresh_file_list()

    #Populate the file list
    def refresh_file_list(self):
        #Delete Current File List
        for i in self.file_list.get_children():
            self.file_list.delete(i)
        
        current_path = self.current_directory.get()
        #Repopulate the file list
        for item in os.listdir(current_path):
            full_path = os.path.join(current_path, item)
            if os.path.isfile(full_path):
                type_ = 'File'  
            else:
                type_ = 'Folder'
            if os.path.isfile(full_path):
                size = os.path.getsize(full_path)  
            else:
                size=''
            self.file_list.insert('', 'end', values=(item, type_, size))

    def update_cache(self, directory, entry_name, is_folder=False):
        #Update the cache with a new entry.
        if directory in self.directory_cache:
            if is_folder:
                self.directory_cache[directory]["folders"].append(entry_name)
            else:
                self.directory_cache[directory]["files"].append(entry_name)

    def remove_from_cache(self, path, is_folder=False):
        #Remove a file/folder from the cache.
        directory, entry_name = os.path.split(path)
        if directory in self.directory_cache:
            if is_folder:
                self.directory_cache[directory]["folders"].remove(entry_name)
            else:
                self.directory_cache[directory]["files"].remove(entry_name)

    def update_cache_on_rename(self, old_path, new_path):
        #Update the cache after a rename operation.
        old_directory, old_name = os.path.split(old_path)
        new_directory, new_name = os.path.split(new_path)

        if old_directory in self.directory_cache:
            if old_name in self.directory_cache[old_directory]["folders"]:
                self.directory_cache[old_directory]["folders"].remove(old_name)
                self.directory_cache[new_directory]["folders"].append(new_name)
            elif old_name in self.directory_cache[old_directory]["files"]:
                self.directory_cache[old_directory]["files"].remove(old_name)
                self.directory_cache[new_directory]["files"].append(new_name)

    def update_cache_on_move(self, source_path, destination_directory):
        #Update the cache after a move.
        source_directory, entry_name = os.path.split(source_path)

        if source_directory in self.directory_cache:
            # Remove cache from source
            if entry_name in self.directory_cache[source_directory]["folders"]:
                self.directory_cache[source_directory]["folders"].remove(entry_name)
            elif entry_name in self.directory_cache[source_directory]["files"]:
                self.directory_cache[source_directory]["files"].remove(entry_name)

        # Add cache to destination 
        if destination_directory in self.directory_cache:
            if os.path.isdir(source_path):
                self.directory_cache[destination_directory]["folders"].append(entry_name)
            else:
                self.directory_cache[destination_directory]["files"].append(entry_name)
        else:
            # Initialize cache if destination directory was not previously cached
            self.directory_cache[destination_directory] = {"files": [], "folders": []}
            if os.path.isdir(source_path):
                self.directory_cache[destination_directory]["folders"].append(entry_name)
            else:
                self.directory_cache[destination_directory]["files"].append(entry_name)

    #Change Path  
    def open_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.current_directory.set(folder)
            os.chdir(folder)
            self.refresh_file_list()
            
    def create_dir(self):
        selected_directory = filedialog.askdirectory(initialdir=self.current_directory.get(),title="Select Directory")
        if selected_directory:
            new_directory_name = simpledialog.askstring("Input", "Enter the name for the new folder:")
            if new_directory_name:
                new_directory_path = os.path.join(selected_directory, new_directory_name)
                try:
                    os.makedirs(new_directory_path)
                    self.update_cache(selected_directory, new_directory_name, is_folder=True)
                    self.refresh_file_list()
                    messagebox.showinfo("Success",f"Directory '{new_directory_name}' created at {new_directory_path}")
                except FileExistsError:
                    messagebox.showerror("Error",f"Directory '{new_directory_name}' already exists.")
                except Exception as e:
                    messagebox.showerror("Error",f"An error occurred: {e}")
            else:
                messagebox.showwarning("No name provided for the new directory.")

    def create_file(self):
        filename = filedialog.asksaveasfilename(initialdir=self.current_directory.get(), title="Create File")
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write("") 
                self.refresh_file_list()
                messagebox.showinfo("Success", f"File '{os.path.basename(filename)}' created.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create file: {e}")
            else:
                messagebox.showerror("File Access Error", "The file is currently being accessed. Please try again later.")

    def rem_dir(self):
        selected_directory = filedialog.askdirectory(initialdir=self.current_directory.get(),title="Select Directory")
        if selected_directory:
            try:
                os.rmdir(selected_directory)
                self.refresh_file_list()
                self.remove_from_cache(selected_directory, is_folder=True)
                messagebox.showinfo("Success",f"{selected_directory} removed")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete directory: {e}")

    def rename_file_folder(self):
        current_path = filedialog.askopenfilename(initialdir=self.current_directory.get(), title="Select File/Folder to Rename")
        if current_path:
            _, file_extension = os.path.splitext(current_path)
            new_name = filedialog.asksaveasfilename(initialdir=self.current_directory.get(), title="New Name for File/Folder",filetypes=[(f"{file_extension} files", f"*{file_extension}")])
            if new_name:
                try:
                    os.rename(current_path, new_name+file_extension)
                    self.refresh_file_list()
                    self.update_cache_on_rename(current_path, new_name)
                    
                    messagebox.showinfo("Success", f"Renamed to '{os.path.basename(new_name)}'")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to rename: {e}")
            else:
                messagebox.showerror("File Access Error", "The file is currently being accessed. Please try again later.")

    
    def read_file(self):
        try: 
            file_path = filedialog.askopenfilename(title="Select a Text File", filetypes=[("Text Files", "*.txt"), ("CSV files","*.csv"),("Python Files", "*.py"), ("Java Files", "*.java"), ("C++ Files", "*.cpp"),("C Files","*.c")])
            if file_path:
                #Create new window for reading
                root2 = tk.Tk()
                root2.title("Text File Reader")
                root2.state('zoomed')
                root2.resizable(0, 0)

                frame = tk.Frame(root2)
                frame.pack(expand=True, fill="both", padx=10, pady=10)
                
                text_widget = tk.Text(frame, wrap="word", font=("Times New Roman", 12))
                text_widget.pack(side="left", expand=True, fill="both")

                scrollbar = tk.Scrollbar(frame, orient='vertical', command=text_widget.yview)
                scrollbar.pack(side="right", fill="y")
                text_widget.config(yscrollcommand=scrollbar.set)

                t = os.open(file_path, os.O_RDONLY)
                b = os.stat(file_path).st_size              #Number of Bytes
                content = os.read(t,b)
                os.close(t)
                text_widget.delete(1.0, tk.END)
                text_widget.insert(tk.END, content)
                exit_button = tk.Button(root2, text="Exit", font=("Times New Roman", 12), command=root2.destroy)
                exit_button.pack(pady=10)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file: {e}")

    def write_file(self):
        try:
            file_path = filedialog.askopenfilename(title="Select a Text File",filetypes=[("Text Files", "*.txt"), ("CSV files","*.csv"),("Python Files", "*.py"), ("Java Files", "*.java"), ("C++ Files", "*.cpp"),("C Files","*.c")])
            if file_path:
                self.root.withdraw()
                #New Window For Writing
                root2 = tk.Tk()
                root2.title("Text File Writer")        
                root2.state('zoomed')
                root2.resizable(0,0)

                frame = tk.Frame(root2)
                frame.pack(expand=True, fill="both", padx=10, pady=10)

                text_widget = tk.Text(frame, wrap="word", font=("Times New Roman", 12))
                text_widget.pack(side="left", expand=True, fill="both")

                scrollbar = tk.Scrollbar(frame, orient='vertical', command=text_widget.yview)
                scrollbar.pack(side="right", fill="y")
                t = os.open(file_path, os.O_RDONLY)
                b = os.stat(file_path).st_size
                content = os.read(t,b)
                os.close(t)
                text_widget.delete(1.0, tk.END)
                text_widget.insert(tk.END, content)

                save_button = tk.Button(root2, text="Save", font=("Times New Roman", 12), command=lambda: self.save_file(text_widget, file_path))
                save_button.pack(side="left", pady=10)
                
                exit_button = tk.Button(root2, text="Exit", font=("Times New Roman", 12), command=lambda: (root2.destroy(),self.root.deiconify(),self.root.state("zoomed")))
                exit_button.pack(side="right", pady=10)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open file for writing: {e}")
        
    def save_file(self,text_widget,file_path):
        if file_path:
            try:
                file_content = text_widget.get('1.0', tk.END)
                fd = os.open(file_path, os.O_WRONLY | os.O_TRUNC)             #Delete the Current lines in File
                os.close(fd)
                fd = os.open(file_path,os.O_RDWR|os.O_CREAT)                  
                os.write(fd,str.encode(file_content))                         #Write back the data from text writer
                os.close(fd)
                self.refresh_file_list()
                messagebox.showinfo("Success",f"Written to the file: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to read file: {e}")

    def delete_file_folder(self):
        path = filedialog.askopenfilename(initialdir=self.current_directory.get(), title="Select File/Folder to Delete")
        if path:
            try:
                if os.path.isfile(path):
                    os.remove(path)
                    self.remove_from_cache(path, is_folder=False)
                    
                elif os.path.isdir(path):
                    shutil.rmtree(path)
                    self.remove_from_cache(path, is_folder=True)
                self.refresh_file_list()
                messagebox.showinfo("Success", f"'{os.path.basename(path)}' deleted.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete: {e}")

    def move_file_folder(self):
        source = filedialog.askopenfilename(initialdir=self.current_directory.get(), title="Select File/Folder to Move")
        if source:
            destination = filedialog.askdirectory(title="Select Destination Folder")
            if destination:
                try:
                    shutil.move(source, destination)
                    self.update_cache_on_move(source, destination)
                    self.refresh_file_list()
                    messagebox.showinfo("Success", f"Moved to '{destination}'")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to move: {e}")
            else:
                messagebox.showerror("File Access Error", "The file is currently being accessed. Please try again later.")

    #Refresh Cache
    def refresh_cache(self):
        current_path = self.current_directory.get()
        if os.path.isdir(current_path):
            self.directory_cache[current_path] = {
                "files": [],
                "folders": []
            }
            for entry in os.listdir(current_path):
                entry_path = os.path.join(current_path, entry)
                if os.path.isdir(entry_path):
                    self.directory_cache[current_path]["folders"].append(entry)
                else:
                    self.directory_cache[current_path]["files"].append(entry)
            messagebox.showinfo("Cache Refreshed", f"Cache for '{current_path}' has been refreshed.")
            print(self.directory_cache)
            self.refresh_file_list()

    def quit(self):
        if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
            self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = FileManagerApp(root)
    root.mainloop()

