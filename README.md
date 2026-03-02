\# Network Performance Monitoring Tool



This project is a simple network monitoring tool built in Python. It measures basic network performance metrics such as latency, packet loss, and jitter using the system ping command.

I built this project to better understand how network performance is evaluated and how tools like monitoring systems work behind the scenes.





\## What it does



-Reads a list of hosts from 'hosts.txt'

-sends multiple ping requests to each host

-Calculates: minimum, average and maximum latency (RTT) / Packet loss percentage / Jitter (variation between response times)

-Generates reports in : JSON format and CSV format



The reports are automatically saved in a 'reports' folder. 



\## How to Run



1\) Add the hosts you want to test inside inside 'hosts.txt'.

2\) Open PowerShell inside the project folder.

3\) Run: py monitor.py



After execution, a report will be generated inside the 'reports' directory.



\## Technologies Used



\- Python

\- TCP/IP (ICMP via ping)

\- Subprocess module

\- Regular expressions (regex)

\- JSON and CSV file handling





