# Package delivery database

## Set Up
    #set up virtual environment
    source venv/bin/activate 

    #install dependencies 
    pip install -r requirements.txt

    # start docker for oracle (macOS users)
    docker start oracle-free
    docker ps           # check docker status
    docker logs -f oracle-free

    #launch app
    python app.py
    

## Project Design 
A Flask (Python 3.11) web application that functions as both a customer and employee interface for a package delivery system. Utilizes Python Flask for backend, Oracle for database and frontend built with HTML, CSS and Javascript.

_Tech Stack_
- Backend: Python Flask
- Frontend: HTML, CSS, JavaScript
- Database: Oracle
- Hosting: 

_Git Repo Structure_
```text
.
├── app.py                              # backend Python Flask - routing, roles, authorization
├── config.py                           # configuring Flask and Oracle db
├── db                                  # database - initialization, sample data
│   ├── database.py
│   ├── package_tracking.ddl
│   └── sample_data.sql
├── er_diagram                          # ER Diagram
│   └── Relational_2.png
├── models.py                           # backend login authentication and functionality
├── README.md                           
├── requirements.txt          
├── static                              # frontend styling - CSS & JavaScript
│   ├── css
│   │   └── style.css
│   └── js
│       └── script.js
└── templates                           # frontend pages - HTML
    ├── customer                        # customer pages
    │   └── ...
    ├── employee                        # employee pages
    │   └── ...
    └── ...                             # common pages for customers and employees
```

