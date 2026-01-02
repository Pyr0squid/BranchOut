# Dev Log
Include name, date, category, feature, file(s) changed, etc

## October 15th - Abby
**Category:** Project Management/Documentation  
**File(s) affected:** DevLog.md (this one)  
I made this markdown dev log file, and this example entry!  
**Reflection:** I could and should have done this earlier, but at least it's done now!  
**Looking Forward:** I will encourage the other team members to contribute their progress so far and keep contributing as we progress throughout the semester.  

## October 15th - Adam
**Category:** FrontEnd  
**File(s) affected:** frontend/  
Uploaded frontend folder (and then updated it so the sample data is closer to the SQL database)  
**Reflection:** still not perfect and needs more work but can *theoretically* be hooked up to everything else now  
**Looking Forward:** I will work on updating the build function further and hooking it up to the database soon  

## October 18th - Jacob
**Category:** Networking  
**File(s) affected:** networking/  
Implemented Two-way file transfer  
**Reflection:** Functional but needs in-depth testing to ensure data integrity, solution a little clunky  
**Looking Forward:** Will start implementing the hash finger-printing  

## October 22nd - Adam
**Category:** FrontEnd  
**File(s) affected:** frontend/  
updated sample data and build function. split some of the functions in App.jsx to be their own files now for easier editing  
**Reflection:** much more ready to be connected to database now  
**Looking Forward:** need to connect to database and then add some extra functionality past that  

## October 27th - Abby
**Category:** Database/backend+frontend  
**File(s) affected:** (on branch backend-adding-person-class-and-connecting-to-db) frontend/BranchOutFrontEnd/src/SampleTreeData.jsx  
added 15 new sample family members as well as matching parent-child relationships that should be logical  
**Reflection:** I tried to make sure the parent-child relationships make sense, but won't be able to confirm without visualization/testing. Current attributes for data are rudimentary and likely will be changed to reflect more accurate data once it works  
**Looking Forward:** Use visualization of graph to test/verify once connected  

## October 28th - Jacob
**Category:** Networking  
**File(s) affected:** networking/networking.py  
Implemented database hashing and comparison  
**Reflection:** Should work, but uncertain  
**Looking Forward:** Need to add levels to hashing, as well as work on in-depth test for both hashing and general networking   

## October 29th - Abby
**Category:** Project Management/Documentation  
**File(s) affected:** DevLog.md (this one)  
I added trailing spaces, bolded subtitles, and made minor tweaks to improve consistency, formatting, and readability of our development log.  
**Reflection:** While this didn't take long, I'm hoping a copyable template/starting point at the end will help people keep formatting consistent as they add new logs.  
**Looking Forward:** The trailing spaces are hardest to remember imo, so I will continue checking and fixing formatting periodically to ensure readability and consistency  

## October 29th - Hayden
**Category:** Testing/QA  
**File(s) affected:** backend/tests/  
Created basic tests for network hashing function, as well as backend/frontend interaction  
**Reflection:**  Basic tests are more or less done, and should be failing (for now)  
**Looking Forward:**  Starting work on the more specific features and product requirements  

## October 29th - Adam
**Category:** Frontend/Backend  
**File(s) affected:**  frontend/app.jsx, frontend/sampletreedata.jsx, frontend/connections.jsx, backend/database/Frontend_Connection.py, README  
Finally have connected the database and frontend. frontend now displays the data in the SQL database I've added to the readme to show how others can set it up to test as well.  
**Reflection:**  certainly not my best work and kind've shoddy atm but I just wanted to have something that functions before it is pretty. Also I lost track of time and now i might be a little late to class.    
**Looking Forward:**  I'm a bit behind on some functionality on the frontend and it definitely needs more buttons and ways to actually add stuff to the database so I will be trying to work on that soon.  

## November 3rd - Mason  
**Category:** Backend  
**File(s) affected:**   database/__init__.py  
                        database/db_conn.py  
                        database/load_pseudo_data.py  
                        database/person_repository.py  
                        database/relation_repository.py  
                        main.py  
                        models/__init__.py  
                        models/person.py  
                        models/relation.py  
**Reflection:**  I created Person and Relation classes to handle data from both tables. Each also has a respective repository file which handles the SQL for that class. Currently you can insert, update, delete, and search both tables, but there's not yet a join method. Example applications are in backend/main.py. If you add data and want to reset the DB, run `make reset` for a fresh DB.  
**Looking Forward:**  Need to modify the frontend connection with the above changes, I can work on that this week, will have plenty of time now that I've "survived" exams.  

## Nov 5 - Adam  
**Category:** Frontend/Backend  
**File(s) affected:** Frontend_connection.py, person_repository.py, sampletreedata.jsx  
**Reflection:**  basically just changed how the frontend connection got data from the new repository files and adjusted the build function accordingly. added a small change to person_repository because it wasnt exporting the id.  
**Looking Forward:**  working on more frontend features  

## Nov 10 - Adam  
**Category:** Frontend  
**File(s) affected:** app.jsx, addpersonbutton.jsx, addsynctreebutton.jsx  
**Reflection:**  added buttons to the frontend so they should be ready to hook up to functions  
**Looking Forward:**  working on more frontend features  

## Nov 11 - Adam
**Category:** Frontend  
**File(s) affected:**Frontend_Connection.py, person_Repository.py, AddPersonButton.jsx, App.jsx, Connections.jsx, SyncTreesButton.jsx  
**Reflection:**  you can now add people to the database through the frontend. you can also add relations to the database by connecting the nodes. small change in the backend files mainly just so it returns the id in the get_by_id function  
**Looking Forward:**  more frontend stuff coming soon, mainly the hookup to the networking side of things and then just aesthetic changes  

## Nov 11 - Abby
**Category:** Database  
**File(s) affected:** backend/start_data.xslx (like 8 times)   
**Reflection:** added bdays, sex, maiden name, spouse and child relations that make sense based on a tree I drew, need to update functions to see if relations work but insertion works!  
**Looking Forward:** test more thoroughly, update load_people function in load_pseudo_data.py to account for new columns (bday and maiden name, others are extraneous for clarity)  

## Nov 11 - Jacob
**Category:** Networking  
**File(s) affected:** networking/networking.py  
**Reflection:** Fixed file transfer and database hashing to account for container, and added database combining. Straightend out the file naming system, and added file clean up for when transfer finished.   
**Looking Forward:** Need to test everything, then connect to frontend  

## Nov 12 - Hayden
**Category:** Testing  
**File(s) affected:**  tests/(frontend/api.test.js),(network_tests/test_p2p_merge.py), (person_DB.py), test_person_DB.py), (test_person_model.py)  
**Reflection:** Implemented all basic and advanced tests, completing the "must" requirements.
Setup tests for the eventual completion of merging.  
**Looking Forward:** Starting on the "should" requirements as well as coverage testing  

## Nov 18 - Jacob  
**Category:** Networking  
**File(s) affected:** networking/networking.py, networking/formal_test.py  
**Reflection:** Fixed minor bugs in networking.py; added test for all functions in networking.py that do not rely on database  
**Looking Forward:** Need to add test for database related functions, then connect to frontend  

## November 18 - Adam  
**Category:** Frontend  
**File(s) affected:**App.jsx, SampleTreedata.jsx, AddPersonButton.jsx  
**Reflection:** rewrote the whole buid function so now it is heavily simplified and just uses a new library called elkjs to format it  
**Looking Forward:** i still need to test it so once i can get the database connection up and working again ill debug it more.  

## November 19 - Hayden  
**Category:** Testing  
**File(s) affected:** test_person_DB.py, api.test.js  
**Reflection:** Added coverage as far as testing the 'Should' test specs for backend and frontend, verified merger testing  
**Looking Forward:** Need to add coverage testing and revise which 'Could' requirements will be added  

## November 19 - Abby 
**Category:**  Database  
**File(s) affected:**  backend/start_data2.xslx  
Added new sheet with 5 ppl including duplicate of Machine Gun Kelly and his bio family including Machine Gun Kelly Sr. for duplicate merge testing.  
**Reflection:** should be good  
**Looking Forward:** to be tested  

## November 19 - Adam  
**Category:** Frontend  
**File(s) affected:**App.jsx, SampleTreedata.jsx, AddPersonButton.jsx, sidepanel.jsx, frontend_connection.py, connections.jsx  
**Reflection:** frontend is now functional to display the database  
**Looking Forward:** i will need to continue working on the formatting to get it to look nicer and i need to potentially fix some problems with adding people/relationships to the database  

## November 25 - Jacob  
**Category:** Networking  
**File(s) affected:** networking.py, Frontend_Connection.py, connections.jsx, SyncTreesButton.jsx  
**Reflection:** added functionality for SyncTrees Button  
**Looking Forward:** Need to continue with testing, including two device tests  

## November 29 - Jacob  
**Category:** Main  
**File(s) affected:** main.py  
**Reflection:** Created a main function for program. Currently starts docker, sets up database, starts frontend connection, starts frontend, and opens browser to localhost:5173  
**Looking Forward:** Need to add a way to detect when webpage closes to shut down all processes and end program, currently leaves all processes still running and need to force terminate python program and manually close docker  

## December 6 - Jacob  
**Category:** Networking  
**File(s) affected:** networking.py  
**Reflection:** Added Duplicate Handler 
**Looking Forward:** Works well  

## Date - Person (Template)
**Category:**  
**File(s) affected:**  
don't forget trailing spaces for each new line  
**Reflection:**  
**Looking Forward:**  
