from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def trace_location(phone_number):
    url = "https://calltracer.in"
    headers = {
        "Host": "calltracer.in",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = {"country": "IN", "q": phone_number}

    try:
        response = requests.post(url, headers=headers, data=payload)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            try:
                location = {
                    "number": phone_number,
                    "mobile_state": soup.find(string="Mobile State").find_next("td").text.strip(),
                    "reference_city": soup.find(string="Refrence City").find_next("td").text.strip(),
                    "hometown": soup.find(string="Hometown").find_next("td").text.strip(),
                    "mobile_locations": soup.find(string="Mobile Locations").find_next("td").text.strip(),
                    "tower_locations": soup.find(string="Tower Locations").find_next("td").text.strip(),
                    "country": soup.find(string="Country").find_next("td").text.strip(),
                }
                return location
            except Exception:
                return {"error": "Unable to extract location details"}
        else:
            return {"error": f"HTTP Status Code: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}

@app.route("/trace", methods=["GET"])
def trace_api():
    phone = request.args.get("phone")
    if not phone:
        return jsonify({"error": "phone parameter is required"}), 400

    result = trace_location(phone)
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
