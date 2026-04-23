# COMP2322 Web Server

##Description
This project is for COMP2322 Computer Networking assignment, to build a simple HTTP web server using Python.

##Features
1. Support GET and HEAD method
2. Handle 200, 400, 403, 404, 304 responses
3. Support image and text file
4. Support keep-alive and close connection
5. Multi-threaded server
6. Log file for requests

##How to run

1. Open project folder:
cd comp2322_project

2. Run server:
python3 server.py

3. Open in browser
http://127.0.0.1:10000

##Test commands:
curl -i http://127.0.0.1:10000/index.html
curl -i -X POST http://127.0.0.1:10000/index.html
curl -v --path-as-is "http://127.0.0.1:10000/../secret.txt"
curl -i http://127.0.0.1:10000/abc.html
curl -i http://127.0.0.1:10000/index.html
curl -i -H "If-Modified-Since: Wed, 22 Apr 2026 06:53:51 GMT" http://127.0.0.1:10000/index.html
curl -I http://127.0.0.1:10000/index.html
cat server.log
curl -i http://127.0.0.1:10000/test.jpg or curl -i http://127.0.0.1:10000/image.jpg
