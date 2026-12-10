import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

import matplotlib.pyplot as plt

data = Path(__file__).with_name("students.json")


class StudentHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/students":
            self.send_error(404, "Not found")
            return

        try:
            body = data.read_bytes()
        except OSError:
            self.send_error(500, "Could not read the student dataset")
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)



def fetch_students(api_url):
    with urlopen(api_url, timeout=10) as response:
        return json.load(response)


def create_chart(students):
    names = []
    scores = []
    for student in students:
        names.append(student["name"])
        scores.append(student["score"])

    plt.bar(names, scores)
    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.show()
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Calculate and chart student scores.")
    parser.add_argument("api_url", nargs="?", help="Student scores API URL")
    args = parser.parse_args()

    server = None
    try:
        api_url = args.api_url
        if not api_url:
            server = HTTPServer(("127.0.0.1", 0), StudentHandler)
            Thread(target=server.serve_forever, daemon=True).start()
            api_url = f"http://127.0.0.1:{server.server_port}/students"
        students = fetch_students(api_url)
        if not students:
            print("No student scores found.")
            return 0

        scores = [student["score"] for student in students]
        average = sum(scores) / len(scores)
        print(f"Average score: {average:.2f}")
        create_chart(students)
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
