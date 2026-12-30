import argparse
import ipaddress
import sys

import requests


def valid_ip(value):
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        raise argparse.ArgumentTypeError(f"Ogiltig IP-adress: {value}")


def valid_port(value):
    if not value.isdecimal() or not 1 <= int(value) <= 65535:
        raise argparse.ArgumentTypeError(f"Ogiltig port: {value}")
    return int(value)


def parse_args():
    parser = argparse.ArgumentParser(description="Hämtar flaggan i Lab 1")
    parser.add_argument("-i", "--ip", type=valid_ip, default="10.3.10.104")
    parser.add_argument("-p", "--port", type=valid_port, default=3000)
    return parser.parse_args()


def post(session, url, field, token=None, body=None):
    """Skickar en POST och plockar ut ett fält ur JSON-svaret."""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = session.post(url, headers=headers, json=body, timeout=5)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get(field), str):
        raise ValueError(f"Fältet '{field}' saknas i svaret: {data}")
    return data[field]


def main():
    args = parse_args()
    api = f"http://{args.ip}:{args.port}/api"

    try:
        with requests.Session() as session:
            token = post(session, f"{api}/token", "token")
            secret = post(session, f"{api}/verify", "secret", token=token)
            flag = post(session, f"{api}/flag", "flag", token=token,
                        body={"secret": secret})
        print(flag)
    except requests.exceptions.HTTPError as error:
        sys.exit(f"HTTP-fel: {error}\n{error.response.text}")
    except requests.exceptions.ConnectionError:
        sys.exit("Kunde inte ansluta. Är API:t och Tailscale igång?")
    except requests.exceptions.Timeout:
        sys.exit("API:t svarade inte i tid.")
    except (requests.exceptions.RequestException, ValueError) as error:
        sys.exit(f"Fel: {error}")


if __name__ == "__main__":
    main()
