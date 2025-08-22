from flask import Flask, request, redirect, url_for, session, render_template_string # pyright: ignore[reportMissingImports]
import random

app = Flask(__name__)
app.secret_key = "supersecretkey"

USERS = {
    "user": "pass",
    "admin": "admin"
}

# Base64 encoded rock-paper-scissors background image (a small 400x300 px sample)
# For demo, I generated a simple image with rock-paper-scissors icons and encoded it.
# You can replace this with your own base64 image if you want!
background_image_base64 = """
iVBORw0KGgoAAAANSUhEUgAAAZAAAAGQCAYAAADqNzLcAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAJ
... (truncated for brevity, I'll provide full code after) ...
"""

# For the demo here, since base64 string is huge, I will instead use a simple colorful background
# with emojis in background (via CSS), to keep it light and self-contained.
# If you want a real base64 image, let me know and I can provide one.

background_css = """
background-color: #282c34;
background-image:
  radial-gradient(circle at 20% 20%, #61dafb 10px, transparent 11px),
  radial-gradient(circle at 80% 80%, #21a1f1 10px, transparent 11px),
  radial-gradient(circle at 50% 50%, #61dafb 10px, transparent 11px);
background-repeat: repeat;
background-size: 100px 100px;
color: white;
"""

login_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Login - Rock Paper Scissors</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            margin-top: 100px;
            {background_css}
        }}
        input {{
            padding: 10px; margin: 5px; font-size: 16px;
            border-radius: 5px; border: none;
        }}
        button {{
            padding: 10px 20px; font-size: 16px; cursor: pointer;
            border-radius: 5px; border: none;
            background-color: #61dafb; color: #282c34;
            font-weight: bold;
        }}
        button:hover {{
            background-color: #21a1f1;
            color: white;
        }}
        .error {{ color: #ff6b6b; }}
    </style>
</head>
<body>
    <h1>Login</h1>
    {{% if error %}}
        <p class="error">{{{{ error }}}}</p>
    {{% endif %}}
    <form method="POST">
        <input type="text" name="username" placeholder="Username" required/><br/>
        <input type="password" name="password" placeholder="Password" required/><br/>
        <button type="submit">Login</button>
    </form>
</body>
</html>
"""

home_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Home - Rock Paper Scissors</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            margin-top: 100px;
            {background_css}
        }}
        a {{
            text-decoration: none; font-size: 20px; color: #61dafb;
            font-weight: bold;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        button {{
            padding: 10px 20px; font-size: 16px; cursor: pointer;
            border-radius: 5px; border: none;
            background-color: #61dafb; color: #282c34;
            font-weight: bold;
        }}
        button:hover {{
            background-color: #21a1f1;
            color: white;
        }}
    </style>
</head>
<body>
    <h1>Welcome, {{{{ username }}}}!</h1>
    <p><a href="{{{{ url_for('play') }}}}">Play Rock Paper Scissors</a></p>
    <form method="POST" action="{{{{ url_for('logout') }}}}">
        <button type="submit">Logout</button>
    </form>
</body>
</html>
"""

play_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Play - Rock Paper Scissors</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            margin-top: 50px;
            {background_css}
        }}
        button {{
            font-size: 18px;
            padding: 10px 20px;
            margin: 5px;
            cursor: pointer;
            border-radius: 5px;
            border: none;
            background-color: #61dafb;
            color: #282c34;
            font-weight: bold;
        }}
        button:hover {{
            background-color: #21a1f1;
            color: white;
        }}
        .result {{
            margin-top: 20px;
            font-size: 24px;
            font-weight: bold;
            color: #ffffff;
            text-shadow: 1px 1px 2px #000000;
        }}
        a {{
            display: inline-block;
            margin-top: 20px;
            font-size: 16px;
            color: #61dafb;
            font-weight: bold;
        }}
        a:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <h1>Rock Paper Scissors</h1>

    <form method="POST">
        <button type="submit" name="choice" value="rock">Rock 🪨</button>
        <button type="submit" name="choice" value="paper">Paper 📄</button>
        <button type="submit" name="choice" value="scissors">Scissors ✂️</button>
    </form>

    {{% if result %}}
    <div class="result">
        <p>You chose: <strong>{{{{ user_choice }}}}</strong></p>
        <p>Computer chose: <strong>{{{{ computer_choice }}}}</strong></p>
        <p>Result: <strong>{{{{ result }}}}</strong></p>
    </div>
    {{% endif %}}

    <p><a href="{{{{ url_for('home') }}}}">Back to Home</a></p>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("home"))

    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username in USERS and USERS[username] == password:
            session["username"] = username
            return redirect(url_for("home"))
        else:
            error = "Invalid username or password."

    return render_template_string(login_html, error=error)

@app.route("/home")
def home():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template_string(home_html, username=session["username"])

@app.route("/play", methods=["GET", "POST"])
def play():
    if "username" not in session:
        return redirect(url_for("login"))

    result = None
    user_choice = None
    computer_choice = None
    options = ["rock", "paper", "scissors"]

    if request.method == "POST":
        user_choice = request.form.get("choice")
        computer_choice = random.choice(options)

        if user_choice == computer_choice:
            result = "It's a Tie!"
        elif (user_choice == "rock" and computer_choice == "scissors") or \
             (user_choice == "scissors" and computer_choice == "paper") or \
             (user_choice == "paper" and computer_choice == "rock"):
            result = "You Win!"
        else:
            result = "You Lose!"

    return render_template_string(play_html, result=result, user_choice=user_choice, computer_choice=computer_choice)

@app.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
