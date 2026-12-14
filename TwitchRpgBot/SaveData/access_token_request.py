from flask import Flask, request

# Access token will expire in 30 days. Will need to set up refresh token later.

app = Flask(__name__)

@app.route("/")
def catch_token():
    return """
        <script>
        const hash = window.location.hash;
        document.write("Access token: " + hash);
        </script>
    """

if __name__ == "__main__":
    app.run(port=8000)