import socket
import threading
import time
from hashlib import sha256 as hash
import csv
import os
import sys
import struct
import psycopg2
import database.db_conn as db
from database.person_repository import PersonRepository
from database.relation_repository import RelationRepository
from models.person import Person
from models.relation import Relation

# run when connection desired, uses udp server to listen, returns broadcasting devices address as ("ip", port)
def listen_for_node(port = 48621): 
    server_port = port

    # SOCK_DRAM for UDP, needed to recieve broadcast address
    server_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)

    server_socket.bind(("", server_port))

    print("Listening for Node")

    # recieve port to connect to from broadcaster
    transfer_port, addr = server_socket.recvfrom(2048)

    # close socket
    server_socket.close()

    # format broadcaster's address and return it
    node_addr = (addr[0], int(transfer_port))
    print("Node Address: ", node_addr)
    return node_addr

def get_broadcast():
    hostname = socket.gethostname()
    ip = socket.gethostbyname(hostname)

    try:
        # Get netmask using ioctl (Linux) or fallback if Windows
        # Windows does not support SIOCGIFNETMASK, so fallback is used
        netmask = "255.255.255.0"  # DEFAULT /24 (best-effort)

        ip_packed = struct.unpack("!I", socket.inet_aton(ip))[0]
        mask_packed = struct.unpack("!I", socket.inet_aton(netmask))[0]
        broadcast_packed = (ip_packed & mask_packed) | (~mask_packed & 0xffffffff)

        return socket.inet_ntoa(struct.pack("!I", broadcast_packed))
    except:
        # If anything fails → fallback broadcast
        return "255.255.255.255"

# button to connect, uses client to broadcast ip, then looks for connectionss to server
def broadcast_ip(port = 48621, transfer_port = 48620): 
    broadcast_ip = get_broadcast()
    server_port = port

    # launch client
    client_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)

    # enable broadcasting
    client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    # bind to wifi/ethernet interface
    client_socket.bind(("", 0))

    # send udp message consisting of port client should connect to
    print("sending broadcast")
    client_socket.sendto(str(transfer_port).encode(), (broadcast_ip, server_port))

    # close socket
    client_socket.close()

# takes a list of hashable objects and converts it into a single hashed string of hex digits, which is returned
def hash_list(hashable_list):
    h = hash()
    for i in hashable_list:
        if type(i) != type(None):
            h.update(i.encode())
    
    return h.hexdigest()

# generates a file of hashes from a database file, and returns it
def hash_database():
    # connect to table of people in database
    person_repo = PersonRepository()

    # get every entry from table
    person_arr = person_repo.get_all()

    # generate a list of hashes from data records, excluding misc_info
    list_hashes = []
    for i in person_arr:
        person_info = i.to_tuple()
        hashable = []
        for attribute in person_info[:-2]:
            if type(attribute) != type(None):
                hashable.extend(str(attribute))
        list_hashes.append(hash_list(hashable))

    # create a list of hashed list, varying number of features per hash

    return list_hashes

def write_hash_to_file(hash_list):
    # create new csv file and write list of hashes to it
    hash_file = open("temp/hash_file.csv", "w", newline='')
    wr = csv.writer(hash_file, quoting=csv.QUOTE_ALL)
    wr.writerow(hash_list)

    hash_file.close()

# compares hashes contained in hash_file.csv to hashes contained in hash_compare.csv, return 1 if hashes match enough
def compare_hashes():
    # set parameter for counting a match
    match_parameter = 1
    match_val = 0

    # read the contents of hash_file.csv into an array
    myfile = open("temp/hash_file.csv", "r")
    rd = csv.reader(myfile)
    myhashes = []
    for lines in rd:
        myhashes = lines
    myfile.close()

    # read the contents of hash_compare.csv into an array
    theirfile = open("temp/hash_compare.csv", "r")
    rd = csv.reader(theirfile)
    theirhashes = []
    for lines in rd:
        theirhashes = lines
    theirfile.close()

    # compare contents of arrays
    for i in myhashes:
        if i in theirhashes:
            match_val += 1

    # delete stored hashes
    os.remove("temp/hash_compare.csv")
    os.remove("temp/hash_file.csv")

    return True if match_val >= match_parameter else False 

# exports postgresql database into a file for easy transfer
def export_database(cursor, file = sys.stdout, seperator = ','):
    file.write("Person\n")
    cursor.copy_to(file, 'person', seperator)
    file.write("Relationship\n")
    cursor.copy_to(file, 'relationship', seperator)

# handles duplicates after importing
def handle_dupes():
    p_repo = PersonRepository()

    # find duplicate members
    duplicates = p_repo.check_duplicate()
    dup_ids = dict()
    for pair in duplicates:

        # find all members matching duplicate
        people = p_repo.search(first_name=pair[0][0], last_name=pair[0][1], birthday=pair[0][2])

        # calculate the size of each members entry, size being the number of columns filled
        size = []
        for person in people:
            values = person.to_tuple()
            size.append(0)
            for i in values:
                if i != '\\N':
                    size[-1] += 1

        # find the duplicate member with the largest size
        max = 0
        index = 0
        for i in range(len(size)):
            if size[i] > max:
                max = size[i]
                index = i

        # delete all duplicates except the biggest, store ids in dictionary; key = deleted id, value = remaining id
        for i in range(len(people)):
            if i != index:
                dup_id = people[i].id 
                dup_ids[dup_id] = people[index].id
                

    # handle relations
    repo = RelationRepository()
    relations = [(r.person1_id, r.person2_id, r.relation) for r in repo.get_all()]
    for (id1, id2, rel) in relations:

        # look for ids in relation in dup_ids.keys
        if id1 in dup_ids.keys():

            # both ids duplicates
            if id2 in dup_ids.keys():

                # if relation not in table, add it
                if not repo.get_by_child_parent(dup_ids[id1], dup_ids[id2]):
                    repo.insert(Relation(dup_ids[id1], dup_ids[id2], rel))

                # delete the duplicate relationship
                repo.delete(id1, id2)

            # only first is duplicate
            else:

                # if relation not in table, add it
                if not repo.get_by_child_parent(dup_ids[id1], id2):
                    repo.insert(Relation(dup_ids[id1], id2, rel))

                # delete the duplicate relationship
                repo.delete(id1, id2)

        else:

            # only second id is duplicate
            if id2 in dup_ids.keys():   
                
                # if relation not in table, add it
                if not repo.get_by_child_parent(id1, dup_ids[id2]):
                    repo.insert(Relation(id1, dup_ids[id2], rel))

                # delete the duplicate relationship
                repo.delete(id1, id2)

    # delete dups in person table
    for key in dup_ids.keys():
        p_repo.delete(key)

    p_repo.close()
    repo.close()

# import csv of data into database
def import_database(conn, cursor, filename, seperator = ','):
    f = open(filename, 'r')
    file_reader = csv.reader(f)
    cursor.execute("SELECT MAX(id) FROM Person")
    max_id = cursor.fetchone()["max"]

    temp1 = open("temp/tmp1.csv", "w", newline = '')
    temp2 = open("temp/tmp2.csv", "w", newline = '')
    wr1 = csv.writer(temp1)
    wr2 = csv.writer(temp2)
    
    flag = 0
    count = 0
    old_ids = []
    new_ids = []
    for line in file_reader:
        
        if line[0] == "Person":
            flag = 0
            continue
        elif line[0] == "Relationship":
            flag = 1
            continue
        
        newline = line
        if flag == 0:
            count += 1
            if newline[0] != "\\N":
                old_ids.append(newline[0])
                char = max_id + count
                new_ids.append(str(char))
                newline[0] = str(char) 

            wr1.writerow(newline)
        else:
            if newline[0] != "\\N":
                old_id = old_ids.index(newline[0])
                newline[0] = new_ids[old_id] 
            if newline[1] != "\\N":
                old_id = old_ids.index(newline[1])
                newline[1] = new_ids[old_id]

            wr2.writerow(newline)

    f.close()
    temp1.close()
    temp2.close()

    temp1 = open("temp/tmp1.csv", "r")
    temp2 = open("temp/tmp2.csv", "r")
    cursor.copy_from(temp1, "person", seperator)
    cursor.copy_from(temp2, "relationship", seperator)
    conn.commit()

    temp1.close()
    os.remove("temp/tmp1.csv")
    temp2.close()
    os.remove("temp/tmp2.csv")

    # handle duplicates
    handle_dupes()

# sends file using socket connection
def send(conn, filename):
    print("Sending File")
    try:
        try:
            fi = open(filename, "r")
        except:
            print("file not opened")
        # read data from file
        data = fi.read().encode()

        # find the length of data
        header = str(len(data)).zfill(10).encode()

        # send data with length concatenated to front
        conn.sendall(header+data)

        fi.close()
    except:
        print('data not sent')

# recieves file using socket connection
def recv(conn, filename):
    # discover length incoming message
    print("Receiving File")
    length = int(conn.recv(10).decode())

    # begin recieving file data
    data = b""
    while len(data) < length:
        chunk = conn.recv(length - len(data))
        if not chunk:
            break
        data += chunk

    # create a new file server side and write data
    fo = open(filename, "w")
    fo.write(data.decode())
    fo.close()

# handles the server functionality
def server_handler(sock):
    
    # receive hash list from client
    recv(sock, "temp/hash_compare.csv")

    # open hash list and send to client
    send(sock, "temp/hash_file.csv")

    # compare hashes, end connection if not matched
    if not compare_hashes():
        print("No Matching Family Members")
        return
    
    # connect to database and create cursor
    conn = db.get_connection()
    cur = db.create_cursor(conn)

    # export database to csv
    f = open("temp/Project.csv", 'w', newline='')
    export_database(cur, f)
    f.close()

    # receive database from client
    recv(sock, "temp/guest_database.csv")

    # send database to client
    send(sock, "temp/Project.csv")

    # import downloaded file to database
    import_database(conn, cur, "temp/guest_database.csv")

    # delete temporary files
    os.remove("temp/Project.csv")
    os.remove("temp/guest_database.csv")
    os.rmdir("temp")

    cur.close()
    conn.close()

# handles client functionality
def client_handler(sock):

    # send file to server
    send(sock, "temp/hash_file.csv")

    # recieve file from server
    recv(sock, "temp/hash_compare.csv")

    # compare hashes, end connection if not matched
    if not compare_hashes():
        print("No Matching Family Members")
        return
    
    # connect to database and create cursor
    conn = db.get_connection()
    cur = db.create_cursor(conn)

    # export database to csv
    f = open("temp/Project.csv", 'w', newline='')
    export_database(cur, f)
    f.close()

    # Send Database to server
    send(sock, "temp/Project.csv")

    # recieve Database from server
    recv(sock, "temp/guest_database.csv")

    # import downloaded file to database
    import_database(conn, cur, "temp/guest_database.csv")

    # delete temporary files
    os.remove("temp/Project.csv")
    os.remove("temp/guest_database.csv")
    os.rmdir("temp")

    cur.close()
    conn.close()

# run if broadcasting so listener can connect, passes socket to server handler
def server(port = 48620):
    server_port = port

    # create socket object, AF_INET=IPv4 and SOCK_STREAM=TCP
    server_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)

    # bind socket to port, server does not need to know own IP
    server_socket.bind(("", server_port))

    # Argument specifies # of unaccepted connections system allows
    server_socket.listen(1)

    print("The server is ready to recieve")

    flag = True
    while flag:
        # connect to client
        conn, addr = server_socket.accept()
        print("client connection_socket address:", addr)

        # send connection to handler
        server_handler(conn)

        # close client connection
        conn.close()
        
        #flag = True if int(input("1 to continue, 0 otherwise\n")) == 1 else False
        flag = False

    server_socket.close()

def client(port = 48620, ip = "127.0.0.1"): # run to connect to node that was broadcasting; mode 0 for binary read, for db, mode 1 for normal read, for hashes
    # client needs to know which IP:port to connect to
    server_port = port
    server_name = ip

    # launch client
    client_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)

    # create tcp tunnel
    client_socket.connect((server_name, server_port))

    # send connection to handler 
    client_handler(client_socket)  

    # close server connection
    client_socket.close() 

def peer_module(mode):

    # hash own database
    hash_list = hash_database()

    # write hash list to file
    if not os.path.isdir("temp"):
        os.mkdir("temp")
    write_hash_to_file(hash_list)

    # start server or client based on mode
    if mode:
        addr = listen_for_node()
        client(ip = addr[0])
    else:
        thread = threading.Thread(target = server)
        thread.start()
        time.sleep(1)
        broadcast_ip()
        thread.join()
    
if __name__ == "__main__":
    peer_module(int(input("Press 0 to send, 1 for recieve\n")) == 0)