#Imports needed libraries
import tkinter as tk
from tkinter import filedialog as fd 
import pathlib as pl
import pandas as pd 
import matplotlib.pyplot as plt

#Dictionaries to store datasets and summaries, and a variable to track the current file
datasets = {}
current_file = None
summaries = {}

#Initial window setup for uploading datasets
root = tk.Tk()
root.title("Rpy") 
root.geometry("950x600")
def pick_file():
    path = fd.askopenfilename()
    if not path: return
    name = pl.Path(path).stem 
    try:
        datasets[name] = pd.read_csv(path)
        global current_file
        current_file = name
        status_label.config(text=f"Loaded: {name}", fg="green")
        if btn_frame.winfo_ismapped():
            confirm_data()
        else:
            cnfrm_bttn.pack()
    except Exception as e:
        status_label.config(text=f"Error loading {name}: {e}", fg="red")
        cnfrm_bttn.pack_forget()

#Theme setup for the GUI
pref_file = pl.Path("theme_pref.txt")
current_theme = pref_file.read_text().strip() if pref_file.exists() else "light"
def apply_theme():
    if current_theme == "dark":
        bg_color = "black"
        fg_color = "green" 
        btn_text = "Light Mode"
    else:
        bg_color = "white"
        fg_color = "red"
        btn_text = "Dark Mode"

    root.configure(bg=bg_color)
    btn_frame.config(bg=bg_color)
    summary_box.config(bg=bg_color, fg=fg_color, insertbackground=fg_color)
    status_label.config(bg=bg_color, fg=fg_color)
    title_label.config(bg=bg_color, fg=fg_color)
    subtitle_label.config(bg=bg_color, fg=fg_color)
    file_dropdown.config(bg=bg_color, fg=fg_color)
    file_dropdown["menu"].config(bg=bg_color, fg=fg_color)

    all_buttons = [brws_bttn, cnfrm_bttn, columns_button, columns_bxplt_bttn, columns_hist_bttn, save_summary_bttn, upload_new_bttn, theme_bttn]
    for button in all_buttons:
        button.config(bg=bg_color, fg=fg_color, activebackground=fg_color, activeforeground=bg_color)

    theme_bttn.config(text=btn_text)

def toggle_theme():
    global current_theme
    current_theme = "dark" if current_theme == "light" else "light"
    pref_file.write_text(current_theme)
    apply_theme()

#Variable to hold the selected file name for switching between datasets
selected_file_var = tk.StringVar()
def switch_file(chosen_file):
    global current_file
    current_file = chosen_file
    show_col_summary()

#Function to compute summary statistics for numeric columns in the dataset
def get_summary(data, axis=0):
    min_val = data.min(axis=axis)
    q1_val = data.quantile(0.25, axis=axis)
    median = data.median(axis=axis)
    q3_val = data.quantile(0.75, axis=axis)
    max_val = data.max(axis=axis)
    mean = data.mean(axis=axis)
    std = data.std(axis=axis)
    var = data.var(axis=axis)
    n = data.count(axis=axis)
    iqr_val = q3_val - q1_val
    lower_fence = q1_val - 1.5 * iqr_val
    upper_fence = q3_val + 1.5 * iqr_val
    range = max_val - min_val
    return pd.DataFrame({
        "Min": min_val, 
        "Lower Fence": lower_fence,
        "Q1": q1_val,
        "Median": median,
        "Q3": q3_val,
        "Upper Fence": upper_fence,
        "Max": max_val,
        "Mean": mean,
        "Std Dev": std,
        "Variance": var,
        "Range": range,
        "N": n
    })

def show_col_summary():
    summary_box.delete("1.0", tk.END)
    summary_box.insert("1.0", summaries[current_file].to_string())

#Making boxplot and histogram for numeric columns
def make_chart(chart_type):
    num_df = datasets[current_file].select_dtypes(include="number")
    if chart_type == "box":
        plt.figure()
        num_df.boxplot()
    elif chart_type == "hist":
        num_df.hist(edgecolor="black")
    plt.show()

#Confirming the data and removing blank values
def confirm_data():
    df = datasets[current_file]
    datasets[current_file] = df.dropna()  
    df = datasets[current_file]  
    status_label.config(text=f"Blank values removed from {current_file}")
    cnfrm_bttn.pack_forget()  
    brws_bttn.pack_forget() 
    title_label.pack_forget()
    subtitle_label.pack_forget() 
    num_df = df.select_dtypes(include="number")
    col_summary = get_summary(num_df, axis=0)
    summaries[current_file] = col_summary

    selected_file_var.set(current_file)
    file_dropdown["menu"].delete(0, "end")
    for file_name in summaries.keys():
        file_dropdown["menu"].add_command(label=file_name, command=lambda name=file_name: [selected_file_var.set(name), switch_file(name)])
        file_dropdown.pack()

    btn_frame.pack()
    summary_box.pack()
    show_col_summary()

#Saving the summary to a CSV or TXT file
def save_summary():
    save_path = fd.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt")],
        initialfile=f"{current_file}_summary.csv",
    )
    if not save_path:
        return
    if save_path.endswith(".txt"):
        with open(save_path, "w") as f:
            f.write(summaries[current_file].to_string())
    else:
        summaries[current_file].to_csv(save_path)
    status_label.config(text=f"Summary saved", fg="green")

#Upload GUI elements
title_label = tk.Label(root, text="Rpy", font=("Helvetica", 32, "bold"))
title_label.pack(pady=(60, 10))
subtitle_label = tk.Label(root, text="Upload a CSV file to get started", font=("Helvetica", 16))
subtitle_label.pack(pady=(0, 30))
brws_bttn = tk.Button(root, text="Browse", font=("Helvetica", 12, "bold"), padx=20, pady=8, command=pick_file)
brws_bttn.pack()
status_label = tk.Label(root, text="")
status_label.pack()
file_dropdown = tk.OptionMenu(root, selected_file_var, "") 
file_dropdown.pack_forget()
cnfrm_bttn = tk.Button(root, text="Confirm", font=("Helvetica", 12, "bold"), command=confirm_data)
cnfrm_bttn.pack_forget()  

#Summary GUI elements
btn_frame = tk.Frame(root)
columns_button = tk.Button(btn_frame, text="Columns Summary", font=("Helvetica", 12, "bold"), command=show_col_summary)
columns_button.pack(side="left")
columns_bxplt_bttn = tk.Button(btn_frame, text="Columns Boxplot", font=("Helvetica", 12, "bold"), command=lambda: make_chart("box"))
columns_bxplt_bttn.pack(side="left")
columns_hist_bttn = tk.Button(btn_frame, text="Columns Histogram", font=("Helvetica", 12, "bold"), command=lambda: make_chart("hist"))
columns_hist_bttn.pack(side="left")
save_summary_bttn = tk.Button(btn_frame, text="Save Summary", font=("Helvetica", 12, "bold"), command=save_summary)
save_summary_bttn.pack(side="left")
upload_new_bttn = tk.Button(btn_frame, text="Upload New Dataset", font=("Helvetica", 12, "bold"), command=pick_file)
upload_new_bttn.pack(side="left")
theme_bttn = tk.Button(root, text="Dark Mode", font=("Helvetica", 12, "bold"), command=toggle_theme)
theme_bttn.place(relx=1.0, rely=1.0, anchor="se", x=-15, y=-15)
summary_box = tk.Text(root, height=25, width=130, font=("Courier", 10), wrap="none")
apply_theme()
root.mainloop()