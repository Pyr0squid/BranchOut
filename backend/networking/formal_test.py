import pytest
import networking.networking as net
import socket
import csv
import os
import threading
import time
from hashlib import sha256 as hash
import psycopg2
import database.db_conn as db
from database.person_repository import PersonRepository
from models.person import Person

# wrapper to allow threads to return values
class CustomThread(threading.Thread):
    def __init__(self, group=None, target=None, name=None, args=(), kwargs={}, verbose=None):
        # Initializing the Thread class
        super().__init__(group, target, name, args, kwargs)
        self._return = None

    # Overriding the Thread.run function
    def run(self):
        if self._target is not None:
            self._return = self._target(*self._args, **self._kwargs)

    def join(self):
        super().join()
        return self._return

# used to get the outgoing ip of the device test is run on  
def get_primary_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # connect to an unreachable address on the same subnet
        s.connect(('255.255.255.255', 1))
        ip = s.getsockname()[0]
    except:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

# test both server and client functionality
def test_server_client():
    os.mkdir('temp')

    send_arr = [1, 2, 3, 4, 5]

    # create test csv file
    f = open("temp/test_send.csv", 'w', newline='')
    wr = csv.writer(f, quoting=csv.QUOTE_ALL)
    wr.writerow(send_arr)
    f.close()

    # start server
    thread = threading.Thread(target = net.server, args=["temp/test_recieve.csv", 1])
    thread.start()
    time.sleep(1)

    # launch client
    net.client("temp/test_send.csv", 1)
    
    thread.join()

    # read sent csv
    f = open("temp/test_recieve.csv", 'r')
    rd = csv.reader(f)
    rec_arr = []
    for line in rd:
        rec_arr.extend(line)
    rec_arr = [int(i) for i in rec_arr]

    f.close()

    # delete temp csvs
    os.remove("temp/test_send.csv")
    os.remove("temp/test_recieve.csv")

    # compare recieved vs sent array
    assert rec_arr == send_arr

# test both broadcast_ip and listen_for_node functionality
def test_broadcast_listen():
    # define parameters
    ip = get_primary_ip()
    transfer_port = 48620
    server_port = 48621

    # start listening 
    thread = CustomThread(target=net.listen_for_node, args=[server_port])
    thread.start()
    time.sleep(1)

    # broadcast ip address
    net.broadcast_ip(server_port, transfer_port)

    # retrieve address from listen_for_node thread
    addr = thread.join()

    # compare addr to expected parameters
    assert addr == (ip, transfer_port)

# test hash_list functionality, test hash calculated using an online sha-256 hasher
def test_hash_list(): 
    test_list = ["12", "Jim", "Smith"]
    hash = "f16b63c3496764b589d68c6065eb39bf6ab4a9d1080b1bfd4cbcfab94f5d7e07"
    
    assert net.hash_list(test_list) == hash

# test hash_database functionality with only one person in database
def test_hash_database_one_person():
    # create test parameters
    person_repo = PersonRepository()
    test_list = ["Alice", "Johnson", "1990-05-15"]
    test_person = Person(first_name=test_list[0], last_name=test_list[1], birthday=test_list[2])
    id = person_repo.insert(test_person)

    # execute tested function
    hashed_list = net.hash_database()

    # delete test person from database
    person_repo.delete(id)

    # compare to hash of parameters
    assert hashed_list == [net.hash_list(test_list)]

# test write_hash_to_file functionality
def test_hash_to_file():
    # create a list of hashed objects
    test_list = [["12", "Jim", "Smith"], ["57", "42", "36"]]
    hashed_list = []
    for i in test_list:
        hashed_list.append(net.hash_list(i))

    # test function
    net.write_hash_to_file(hashed_list)

    # retrieve hashes from hash_file.csv
    f = open("temp/hash_file.csv", 'r')
    rd = csv.reader(f)
    for line in rd:
        read_hashes = line
    
    f.close()

    # delete file
    os.remove("temp/hash_file.csv")

    # compare csv hashes to original
    assert read_hashes == hashed_list

# test compare_hashes functionality when matching hash exist
def test_compare_hashes_true():
    # define parameters
    test_list_1 = ["33213213vbf", "ehfesudi", "thisoneshouldmatch", "3j32rhjweidje"]
    test_list_2 = ["njnewirbj3wed", "thisoneshouldmatch", "bububbububd"]

    # create expected .csv files
    f = open("temp/hash_file.csv", 'w', newline='')
    wr = csv.writer(f)
    wr.writerow(test_list_1)
    f.close()

    f = open("temp/hash_compare.csv", 'w', newline='')
    wr = csv.writer(f)
    wr.writerow(test_list_2)
    f.close()

    # test function
    result = net.compare_hashes()

    # delete files
    os.remove("temp/hash_file.csv")
    os.remove("temp/hash_compare.csv")

    # compare result to actual
    assert result == True

# test compare_hashes functionality when matching hash does not exist
def test_compare_hashes_false():
    # define parameters
    test_list_1 = ["33213213vbf", "ehfesudi", "thisoneshouldnotmatch", "3j32rhjweidje"]
    test_list_2 = ["njnewirbj3wed", "thisoneshouldmatch", "bububbububd"]

    # create expected .csv files
    f = open("temp/hash_file.csv", 'w', newline='')
    wr = csv.writer(f)
    wr.writerow(test_list_1)
    f.close()

    f = open("temp/hash_compare.csv", 'w', newline='')
    wr = csv.writer(f)
    wr.writerow(test_list_2)
    f.close()

    # test function
    result = net.compare_hashes()

    # delete files
    os.remove("temp/hash_file.csv")
    os.remove("temp/hash_compare.csv")

    # compare result to actual
    assert result == False

# test export_database funtionality with one person and no relations
def test_export_database_one_person():
    # create test parameters
    person_repo = PersonRepository()
    test_list = ["Alice", "\\N", "Johnson", "\\N", "1990-05-15", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N"]
    test_person = Person(first_name=test_list[0], last_name=test_list[2], birthday=test_list[4])
    id = person_repo.insert(test_person)

    # execute tested function
    cur = db.create_cursor(db.get_connection())
    f = open("temp/test.csv", 'w', newline='')
    net.export_database(cur, f)
    f.close()
    cur.close()

    # delete test person from database
    person_repo.delete(id)

    # read from created file
    f = open("temp/test.csv", 'r')
    rd = csv.reader(f)
    lines = []
    for line in rd:
        lines.append(line)
    f.close()

    os.remove("temp/test.csv")
    
    # compare output to expected
    assert lines == [["Person"], [str(id)] + test_list, ["Relationship"]]

# test import_database functionality with one person and no relations
def test_import_database_one_person():
    # create test parameters
    person_repo = PersonRepository()
    test_list = ["Alice", "\\N", "Johnson", "\\N", "1990-05-15", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N"]
    test_person = Person(first_name=test_list[0], last_name=test_list[2], birthday=test_list[4])
    id = person_repo.insert(test_person)

    # export database to create file to import from
    conn = db.get_connection()
    cur = db.create_cursor(conn)
    f = open("temp/test.csv", 'w', newline='')
    net.export_database(cur, f)
    f.close()

    # execute tested unction
    net.import_database(conn, cur, "temp/test.csv")

    # extract comparison values
    hash_list = net.hash_database()
    cur.execute("SELECT MAX(id) FROM Person")
    max_id = cur.fetchone()["max"]
    cur.close()
    conn.close()

    # delete test person from database
    person_repo.delete(id)
    person_repo.delete(max_id)

    os.remove("temp/test.csv")

    # move to last test
    os.rmdir('temp')

    # compare expected to actual
    assert hash_list[0] == hash_list[1]
    assert max_id == id + 1

# test peer_module functionality with one person and no relations
def test_peer_module_one_person():
    # create test parameters
    person_repo = PersonRepository()
    test_list = ["Alice", "\\N", "Johnson", "\\N", "1990-05-15", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N", "\\N"]
    test_person = Person(first_name=test_list[0], last_name=test_list[2], birthday=test_list[4])
    id = person_repo.insert(test_person)

    # intialize listener
    thread = threading.Thread(target = net.peer_module, args=[1, "temp/Project1.csv", "temp/guest_database1.csv"])
    thread.start()
    time.sleep(1)

    # intialize broadcaster
    net.peer_module(0, "temp/Project2.csv", "temp/guest_database2.csv")
    
    thread.join()

    # extract comparison values
    cur = db.create_cursor(db.get_connection())
    hash_list = net.hash_database()
    cur.execute("SELECT MAX(id) FROM Person")
    max_id = cur.fetchone()["max"]

    # delete test person from database
    person_repo.delete(id)
    person_repo.delete(max_id)

    # compare expected to actual
    assert hash_list[0] == hash_list[1]
    assert max_id == id + 1