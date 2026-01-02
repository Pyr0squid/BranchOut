# How To Run
- In one terminal, run python networking.py and press 0 to start listening
- In second terminal, run another instance and press 1
- Can be ran as module by importing networking.py and using function peer_module(mode), where mode is True for 0 and False for 1

# How currently works
- networking.py 0 opens up a udp server-side socket to listen for other nodes ip address, then opens a client-side socket to send file to other node, and then does 1's to recieve
- networking.py 1 starts a server for receiving the file from the other node in a thread, then broadcasts its ip address to all other nodes on network, then does 0's to send

# Things needed to add
- Hashing
- two way file transfer [Done]
- simplified functions for use by main program
