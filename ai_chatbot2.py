from tkinter import *
import re
import hashlib
from tkinter import scrolledtext, messagebox
from openai import OpenAI
import os
import speech_recognition as sr
import pyttsx3

BG_COLOR="#F4F6F9"
CARD_COLOR="#FFFFFF"
PRIMARY="#1F2937"
ENTRY_BG="#F9FAFB"

is_logged_in=False

# openrouter
client = OpenAI(
    api_key="",
    base_url="https://openrouter.ai/api/v1")


def speak(text):
    engine.say(text)
    engine.runAndWait()


# LOGIN 
def login():
    global is_logged_in

    if is_logged_in:
        messagebox.showinfo("info","users is already logged in")
        return
    username = login_username.get()
    password = login_password.get().strip()
    hashed_password=hashlib.sha256(password.encode()).hexdigest()

    if not os.path.exists("users.txt"):
        messagebox.showerror("Error", "No users found")
        return

    success = False

    with open("users.txt", "r") as f:
        for line in f:
            line=line.strip()
            if line == "":
                continue
            parts = line.split(",")
            if len(parts)!=2:
                continue
            u, p = parts
            print("Entered Username :", username)
            print("Entered Password Hash :", hashed_password)
            print("File Username :", u)
            print("File Password Hash :", p)
            

            if username == u and hashed_password == p:
                success = True
                break

    if success:
        is_logged_in =True
        login_frame.pack_forget()
        open_chatbot()

    else:
        messagebox.showerror("Error","Invalid Username or Password")
#log out
def logout():
    global is_logged_in
    is_logged_in=False
    chatbot_frame.pack_forget()
    login_username.delete(0,END)
    login_password.delete(0,END)
    login_frame.pack(fill="both",expand=True)



def send_message():
    user_msg=user_input.get().strip()
    if user_msg=="":
        return

# Pass validation
def validate_password(password):

    if len(password) < 8:
        return "Password must be at least 8 characters long."

    if not re.search(r"[A-Z]", password):
        return "Password must contain an uppercase letter."

    if not re.search(r"[a-z]", password):
        return "Password must contain a lowercase letter."

    if not re.search(r"\d", password):
        return "Password must contain a number."

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain a special character."

    return None


#SIGNUP
import hashlib
import os
def signup():

    username = signup_username.get()
    password = signup_password.get()

    if username == "" or password == "":
        messagebox.showerror("Error", "Fill all fields")
        return
    error=validate_password(password)

    if error:
        
        messagebox.showerror("invalid password",error)
        return
        
    hashed_password=hashlib.sha256(password.encode()).hexdigest()
    print("users name:",username)
    print("hashed password:",hashed_password)

    if os.path.exists("users.txt"):
        with open("users.txt", "r") as f:
            for line in f:
                line = line.strip()
                if line == "":
                    continue
                parts = line.split(",")
                if len(parts) != 2:
                    continue
                u, p = parts

                if username == u:
                    messagebox.showerror("Error","username already exists")
                    return
            
            with open("users.txt","a") as f:
                f.write(f"{username},{hashed_password}\n")

    messagebox.showinfo("Success", "Signup Successful")
    print("signup sucessful")

    signup_frame.pack_forget()
    login_frame.pack(fill="both", expand=True)
    root.update()

#  CHATBOT 
def open_chatbot():

    global chatbot_win, chat_display, user_input

    chatbot_win = Toplevel()

    chatbot_win.title("Buddy AI Chatbot")
    chatbot_win.geometry("1000x700")
    chatbot_win.configure(bg="#F3F4F6")

    chatbot_win.state("zoomed")      # Opens maximized
    chatbot_win.resizable(True, True)

def listen():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5)

        text = recognizer.recognize_google(audio)
        print("You said:", text)

        user_input.delete(0, END)
        user_input.insert(0, text)

    except Exception as e:
        print("Error:", e)


def send_message():

    user_msg = user_input.get().strip()

    if not user_msg:
        return

    chat_display.config(state=NORMAL)

    chat_display.insert(
        END,
        "🧑 You:\n",
        "user"
    )

    chat_display.insert(
        END,
        f"{user_msg}\n\n"
    )

    chat_display.config(state=DISABLED)

    user_input.delete(0, END)

    try:

        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant."
                },
                {
                    "role": "user",
                    "content": user_msg
                }
            ]
        )

        reply = response.choices[0].message.content

        chat_display.config(state=NORMAL)

        chat_display.insert(
            END,
            "🤖 Buddy AI:\n",
            "bot"
        )

        chat_display.insert(
            END,
            f"{reply}\n\n"
        )

        chat_display.config(state=DISABLED)

        chat_display.yview(END)

    except Exception as e:

        chat_display.config(state=NORMAL)

        chat_display.insert(
            END,
            "⚠ Error:\n",
            "bot"
        )

        chat_display.insert(
            END,
            f"{e}\n\n"
        )

        chat_display.config(state=DISABLED)


def clear_chat():

    chat_display.config(state=NORMAL)
    chat_display.delete(1.0, END)
    chat_display.config(state=DISABLED)


def open_chatbot():

    global chatbot_win, chat_display, user_input

    chatbot_win = Toplevel()

    chatbot_win.title("Buddy AI Chatbot")
    chatbot_win.geometry("1000x700")
    chatbot_win.configure(bg="#F3F4F6")

    chatbot_win.state("zoomed")
    chatbot_win.resizable(True, True)

    # ================= HEADER =================

    header = Frame(
        chatbot_win,
        bg="#111827",
        height=70
    )
    header.pack(fill=X)

    title = Label(
        header,
        text="🤖 Buddy AI",
        font=("Segoe UI", 22, "bold"),
        fg="white",
        bg="#111827"
    )
    title.pack(side=LEFT, padx=20, pady=15)

    # ================= CHAT AREA =================

    chat_frame = Frame(
        chatbot_win,
        bg="#F3F4F6"
    )
    chat_frame.pack(
        fill=BOTH,
        expand=True,
        padx=20,
        pady=20
    )

    chat_display = scrolledtext.ScrolledText(
        chat_frame,
        wrap=WORD,
        font=("Segoe UI", 11),
        bg="white",
        fg="#1F2937",
        relief=FLAT,
        padx=15,
        pady=15
    )

    chat_display.pack(fill=BOTH, expand=True)

    chat_display.tag_config(
        "user",
        foreground="#2563EB",
        font=("Segoe UI", 11, "bold")
    )

    chat_display.tag_config(
        "bot",
        foreground="#10B981",
        font=("Segoe UI", 11, "bold")
    )

    chat_display.config(state=DISABLED)

    # ================= INPUT AREA =================

    bottom = Frame(
        chatbot_win,
        bg="#F3F4F6"
    )
    bottom.pack(
        fill=X,
        padx=20,
        pady=(0, 20)
    )

    user_input = Entry(
        bottom,
        font=("Segoe UI", 12),
        bg="white",
        relief=FLAT
    )

    user_input.pack(
        side=LEFT,
        fill=X,
        expand=True,
        ipady=12,
        padx=(0, 10)
    )

    send_btn = Button(
        bottom,
        text="Send",
        command=send_message,
        font=("Segoe UI", 11, "bold"),
        bg="#10B981",
        fg="white",
        activebackground="#059669",
        activeforeground="white",
        relief=FLAT,
        cursor="hand2",
        padx=20
    )
    send_btn.pack(side=LEFT, padx=(0, 10))
    
    mic_btn = Button(
    chat_frame,
    text="🎤",
    command=listen,
    bg="green",
    fg="white",
    font=("Arial", 12)
    )
    mic_btn.pack(side=LEFT, padx=5)

    

    clear_btn = Button(
        bottom,
        text="Clear",
        command=clear_chat,
        font=("Segoe UI", 11, "bold"),
        bg="#EF4444",
        fg="white",
        activebackground="#DC2626",
        activeforeground="white",
        relief=FLAT,
        cursor="hand2",
        padx=20
    )

    clear_btn.pack(side=LEFT)

    user_input.bind(
        "<Return>",
        lambda event: send_message()
    )

    user_input.focus_set()

#  WINDOW 
root = Tk()
root.title("Buddy AI Project")
root.geometry("1000x700")
root.configure(bg="#F4F6F9")
root.resizable(True,True)
root.state("zoomed")

#  SIGNUP PAGE
TEXT="#111827"
signup_frame = Frame(root, bg=BG_COLOR)
signup_card=Frame(
    signup_frame,
    bg=CARD_COLOR,
    padx=40,
    pady=40
)
signup_card.place(relx=0.5,rely=0.5,anchor="center")
Label(
    signup_card,
    text="Create Account",
    font=("Segoe UI",24,"bold"),
    bg=CARD_COLOR,
    fg=TEXT
).pack(pady=(0,30))


Label(
    signup_card,
    text="Username",
    bg=CARD_COLOR,
    fg=TEXT,
    font=("Segeo UI",11)
).pack(anchor="w")


signup_username = Entry(
    signup_card,
    width=30,
    font=("Segoe UI", 12),
    bg=ENTRY_BG
)
signup_username.pack(ipady=8,pady=(5,20))

Label(
    signup_card,
    text="Password",
    font=("Segoe UI",11),
    bg=CARD_COLOR,
    fg=TEXT
).pack(anchor="w")
signup_password = Entry(
    signup_card,
    show="*",
    width=30,
    font=("Segoe UI", 12),
    bg=ENTRY_BG
)
signup_password.pack(ipady=8,pady=(5,25))

Button(
    signup_card,
    text="Sign Up",
    bg=PRIMARY,
    fg="white",
    font=("Segoe UI",11,"bold"),
    width=20,
    bd=0,
    command=signup
).pack(ipady=8)

Button(
    signup_card,
    text="Back to Login",
    bg=CARD_COLOR,
    fg="#2563EB",
    bd=0,
    cursor="hand2",
    font=("Segoe UI", 10, "underline"),
    command=lambda: (
        signup_frame.pack_forget(),
        login_frame.pack(fill="both", expand=True)
    )
).pack(pady=(15, 0))

signup_frame.pack(fill="both", expand=True)

# LOGIN PAGE 

login_frame = Frame(root, bg=BG_COLOR)

login_card = Frame(
    login_frame,
    bg=CARD_COLOR,
    padx=40,
    pady=40
)
login_card.place(relx=0.5, rely=0.5, anchor="center")

Label(
    login_card,
    text="Welcome Back",
    font=("Segoe UI", 24, "bold"),
    bg=CARD_COLOR,
    fg=PRIMARY
).pack(pady=(0, 30))

Label(
    login_card,
    text="Username",
    bg=CARD_COLOR,
    fg=PRIMARY,
    font=("Segoe UI", 11)
).pack(anchor="w")

login_username = Entry(
    login_card,
    width=30,
    font=("Segoe UI", 12),
    bg=ENTRY_BG,
    relief=FLAT
)
login_username.pack(ipady=8, pady=(5, 20))

Label(
    login_card,
    text="Password",
    bg=CARD_COLOR,
    fg=PRIMARY,
    font=("Segoe UI", 11)
).pack(anchor="w")

login_password = Entry(
    login_card,
    show="*",
    width=30,
    font=("Segoe UI", 12),
    bg=ENTRY_BG,
    relief=FLAT
)
login_password.pack(ipady=8, pady=(5, 25))

Button(
    login_card,
    text="Login",
    bg=PRIMARY,
    fg="white",
    font=("Segoe UI", 11, "bold"),
    width=20,
    bd=0,
    command=login
).pack(ipady=8)

Label(
    login_card,
    text="Don't have an account?",
    bg=CARD_COLOR,
    fg="gray",
    font=("Segoe UI", 10)
).pack(pady=(20, 5))

Button(
    login_card,
    text="Create Account",
    bg=CARD_COLOR,
    fg="#2563EB",
    bd=0,
    cursor="hand2",
    font=("Segoe UI", 10, "underline"),
    command=lambda: (
        login_frame.pack_forget(),
        signup_frame.pack(fill="both", expand=True)
    )
).pack()



#  CHATBOT PAGE
chatbot_frame = Frame(root, bg="white")
header=Frame(
    chatbot_frame,
    bg=PRIMARY,
    height=70,
)
header.pack(fill=X)

Label(
    header,
    text="Mohith AI Chatbot",
    font=("Segoe UI", 20, "bold"),
    bg=PRIMARY,
    fg="white"
).pack(side=LEFT,padx=20,pady=15)

chat_display = scrolledtext.ScrolledText(
    chatbot_frame,
    wrap="word",
    width=200,
    height=25,
    state=DISABLED
)
chat_display.pack(padx=20, pady=10)

user_input = Entry(
    chatbot_frame,
    font=("Arial", 14)
)
user_input.pack(
    fill=X,
    padx=10,
    pady=20
)

button_frame = Frame(
    chatbot_frame,
    bg="white"
)
button_frame.pack()

Button(
    button_frame,
    text="Send",
    bg="green",
    fg="white",
    width=12,
    command=send_message
).pack(side=LEFT, padx=10)

Button(
    button_frame,
    text="Clear",
    bg="red",
    fg="white",
    width=12,
    command=clear_chat
).pack(side=LEFT, padx=10)

root.bind(
    "<Return>",
    lambda event: send_message()
)

root.mainloop()

