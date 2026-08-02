# Source - https://stackoverflow.com/a/23075152
# Posted by Brōtsyorfuzthrāx, modified by community. See post 'Timeline' for change history
# Retrieved 2026-08-02, License - CC BY-SA 4.0

import subprocess, platform

def clear_terminal():
    if platform.system()=="Windows":
        if platform.release() in {"10", "11"}:
            subprocess.run("", shell=True) #Needed to fix a bug regarding Windows 10; not sure about Windows 11
            print("\033c", end="")
        else:
            subprocess.run(["cls"])
    else: #Linux and Mac
        print("\033c", end="")
