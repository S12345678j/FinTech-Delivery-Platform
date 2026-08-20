import subprocess


def unsafe_command(user_input):
    return subprocess.run(
        user_input,
        shell=True,
        capture_output=True,
        text=True,
    )