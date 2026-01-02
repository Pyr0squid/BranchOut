import subprocess
import os
import time
import sys
import webbrowser
import signal

def setupDatabase():
    # open docker desktop
    subprocess.run(r"C:\Program Files\Docker\Docker\Docker Desktop.exe", shell=True)

    # make sure its open
    timeout = 120 # 2 min
    start = time.time()
    running = False
    while(time.time() - start < 120):
        try:
            subprocess.check_output("docker info", stderr=subprocess.STDOUT, shell=True)
            running = True
            break
        except:
            subprocess.CalledProcessError
            time.sleep(2)

    if not running:
        print("Docker Failed to Start")
        sys.exit()

    # look at existing containers
    containers = subprocess.check_output(["docker", "ps", "-a"], text=True)

    # if branch-out container doesn't exist, setup container, else start container
    if "branch_out" not in containers.split():
        # setup database
        print("setting up container")
        subprocess.run("cd backend\database && make up && make apply-init", shell=True)
    else:
        # start database
        print("starting container")
        subprocess.run("cd backend\database && docker compose start", shell=True)

def stopDatabase():
    # stop database
    subprocess.run("cd backend\database && docker compose stop", shell=True)

    # stop docker desktop
    # force-kill all docker backend processes
    docker_procs = [
        "Docker Desktop.exe",
        "com.docker.backend.exe",
        "com.docker.service",
        "com.docker.proxy.exe",
    ]

    for proc in docker_procs:
        subprocess.run(f'taskkill /IM "{proc}" /F 2> nul', shell=True)

def startBackend():
    subprocess.run("pip install -r requirements.txt", shell=True)

    # start Frontend Connection
    proc = subprocess.Popen(r"python backend\Frontend_Connection.py", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

    # return frontend connection process
    return proc

def startFrontend():
    # start frontend
    subprocess.run(
        [r"C:\Program Files\nodejs\npm.cmd", "install"],
        cwd="frontend/BranchOutFrontEnd"
    )

    proc = proc = subprocess.Popen(
        [r"C:\Program Files\nodejs\npm.cmd", "run", "dev"],
        cwd="frontend/BranchOutFrontEnd",
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # return frontend process
    return proc

def openBrowser():
    # open web browser
    open = webbrowser.open_new('http://localhost:5173')
    if not open:
        print("web browser failed to open")
        sys.exit()
    
    return open

def main():
    try:
        setupDatabase()
        proc2 = startBackend()
        proc3 = startFrontend()
        open = openBrowser()
        while(open):
            open = True
    except KeyboardInterrupt:
        print("\nStopping frontend...")
        try:
            proc3.send_signal(signal.CTRL_BREAK_EVENT)
            proc3.wait(timeout=3)
        except:
            pass
        subprocess.run("taskkill /F /T /PID {}".format(proc3.pid), shell=True)
        time.sleep(10)

        print("\nStopping backend...")
        proc2.send_signal(signal.CTRL_BREAK_EVENT)
        proc2.wait(timeout=10)
        time.sleep(10)

        stopDatabase()
        sys.exit()

if __name__ == "__main__":
    main()