import os
import threading
import queue
import sounddevice as sd
from .interpreter import run
from .voice_support import VoiceSupport
from colorama import init, Fore, Style

# Init colorama
init(autoreset=True)

# Queue for passing voice commands to main loop
voice_queue = queue.Queue()

def display_intro():
    ASCII_art = f"""{Fore.MAGENTA}
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::
::::::::::::::;;;;::::::::::::;:::::::::
::::::::::;*%#@@@@#S?+::::+%##@##%+:::::
:::::::::*#@@#%??%S@@@S;:%@@@#S#@@@*::::
::::::::?@@@*::::::;?S*;;@@@S:::+*;:::::
:::::::;@@@*:::::::::::::S@@@S?+;:::::::
:::::::+@@@;:::::::::::::;?#@@@@@S?;::::
:::::::;@@@+::::::::::::::::+*%#@@@@*:::
::::::::%@@#+:::::::*?+;:;+;::::+@@@#:::
:::::::::?@@@S?***?#@@#+%@@#?*+*%@@@S:::
::::::::::;?S@@@@@@@S*;:+%#@@@@@@@@%;:::
:::::::::::::;;+++;:::::::;+**??*+;:::::
::::::::::::::::::::::::::::::::::::::::
{Style.RESET_ALL}"""

    print(f"{Fore.CYAN}ChaiScript Terminal (v - 2.0.0) - Created by Zishan (2025){Style.RESET_ALL}")
    print(ASCII_art)
    print(f"{Fore.YELLOW}Available commands:{Style.RESET_ALL}")
    print(f"  {Fore.CYAN}help{Style.RESET_ALL} - Show the help message")
    print(f"  {Fore.CYAN}run(\"filename\"){Style.RESET_ALL} - Run an external ChaiScript file")
    print(f"  {Fore.CYAN}exit{Style.RESET_ALL} - Exit the terminal\n")

def help_system(displayed):
    if not displayed:
        help_text = f"""{Fore.MAGENTA}
    Welcome to ChaiScripts 1.1.0's help utility!

    Dictionary and Exception Handeling has been added in this new version.
    For more, Please visit our documentation

    If this is your first time using ChaiScript, you should definitely check out
    the tutorial on the internet at zishan108.github.io/Zishan108-ChaiScript-Website-By-Zishan .
    
    To quit this help utility and
    return to the interpreter, just type "quit".

    To get a list of available keywords, symbols, escape sequence characters or built-in functions, type
    "keywords", "symbols", "escape" or "built"
{Style.RESET_ALL}"""
        print(help_text)
        print(f"{Fore.YELLOW}Available topics:{Style.RESET_ALL}")
        displayed = True
    else:
        print(f"{Fore.YELLOW}Available topics:{Style.RESET_ALL}")  

    print()
    return displayed, input(f"{Fore.CYAN}help>{Style.RESET_ALL} ").strip().lower()

def get_valid_input_device():
    try:
        devices = sd.query_devices()
        for idx, d in enumerate(devices):
            if d['max_input_channels'] > 0:
                return idx  # or d['name'] for name-based selection
        return None
    except Exception:
        return None

# -------------------------------
# Voice Listener (background)
# -------------------------------
def voice_listener(voice):
    try:
        while True:
            command = voice.listen()
            if command:
                voice_queue.put(command)
    except Exception as e:
        print(f"Voice listener error: {e}")
        print("Voice Mode disabled.")
        print("Enter To Code In Manual Mode")

# -------------------------------
# Main Loop (CLI + Voice)
# -------------------------------
def main_loop():
    voice_enabled = False  # <-- Add this line at the start
    device_index = get_valid_input_device()
    if device_index is not None:
        try:
            voice = VoiceSupport(device=device_index)
            voice_thread = threading.Thread(target=voice_listener, args=(voice,))
            voice_thread.daemon = True
            voice_thread.start()
            print("Voice Mode enabled.")
            voice_enabled = True  # <-- Set to True if enabled
        except Exception as e:
            print(f"Voice mode error: {e}")
            print("Voice Mode disabled.")
            print("Enter To Code In Manual Mode")
    else:
        print("No mic detected. Voice Mode disabled.")
        print("Enter To Code In Manual Mode")

    

    while True:
        # Prefer voice commands if available
        if voice_enabled and not voice_queue.empty():
            text = voice_queue.get()
            print(f"\n{Fore.YELLOW}🎤 Voice Command: {text}{Style.RESET_ALL}")
        else:
            text = input(f"{Fore.CYAN}ChaiScript > {Style.RESET_ALL}")

        if text.strip() == "":
            continue
        elif text.strip().lower() == "help":
            while True:
                help_displayed, topic = help_system(help_displayed)
                if topic == "quit":
                    break
                elif topic == "commands":
                    print(f"{Fore.MAGENTA}--- Commands Help ---{Style.RESET_ALL}")
                elif topic == "keywords":
                    print(f"{Fore.MAGENTA}--- Keywords Help ---{Style.RESET_ALL}")
                elif topic == "symbols":
                    print(f"{Fore.MAGENTA}--- Symbols Help ---{Style.RESET_ALL}")
                elif topic == "escape":
                    print(f"{Fore.MAGENTA}--- Escape Characters Help ---{Style.RESET_ALL}")
                elif topic == "built":
                    print(f"{Fore.MAGENTA}--- Built-in Functions Help ---{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}Unknown topic. Please try again.{Style.RESET_ALL}")
            continue
        elif text.strip().lower() == "exit":
            print(f"{Fore.RED}Exiting ChaiScript terminal.{Style.RESET_ALL}")
            voice.speak("Exiting ChaiScript terminal.")
            break

        result, error = run('<stdin>', text)
        if error:
            print(f"{Fore.RED}{error.as_string()}{Style.RESET_ALL}")
            voice.speak(error.as_string())
        elif result:
            if hasattr(result, "elements") and len(result.elements) == 1:
                out = repr(result.elements[0])
            else:
                out = repr(result)
            print(f"{Fore.GREEN}{out}{Style.RESET_ALL}")
            voice.speak(out)

# -------------------------------
# Main
# -------------------------------
if __name__ == "__main__":
    print(">>> Starting ChaiScript...")
    display_intro()
    main_loop()
