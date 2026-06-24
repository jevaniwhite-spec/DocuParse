
#importing pandas so we can look at table data
import pandas as pd
from pandas import DataFrame
import mysql.connector as conct
import hashlib

from flask import Flask

# Taken from PythonBackend.py written by ls860
# To run the Flask application, use the following command in your terminal:
# python -m flask --app PythonBackend run
app = Flask(__name__)

#Database setup connection
#This connection is mine(js2377) for the time being we're running this locally off of my machine
#Basic setup so the Manager can connect and grab info from the database

#commented out so Markers can still use the flask environment without having to connect to the database.
def getConn():
    return conct.connect(
        database = 'docuparse', 
        host = "127.0.0.1",
        user = "root",
        password = "1234",
        port = "3306"
)
    
conn = getConn()

#basics for query management and table merging
#Test prompt to see if it will print anything from this table (this is how we will know it was connected)
sqlTest = "SELECT * FROM user_details" 
#creating a datafile frm this so we can see what the tables look like.
test = pd.read_sql(sqlTest, conn)
print(test)

#Table created for the saved documents page. Necessary details are in this table
#Will have to acceptance test this as it takes a file as an input so it'll have 
#to be involved in the manual testing of the web app
def savedDocuments():
    sql1 = "SELECT us.uid, us.first_name, us.last_name, dc.docu_data " \
    "FROM user_details AS us" \
    " RIGHT JOIN document_details AS dc " \
    "ON us.uid = dc.jid"


#savedDocs = pd.read_sql(sql1, conn)

#savedDocs = pd.read_sql(sql1, conn)

#print(savedDocs)


#Login details function that matches the email and password to what is stored in the database
def loginDetails(email, password):
    # login table SQL (grabbing elements from user details to get the details of the user. 
    # Printing this out in a table to make sure the Insertion of the dummy prompt worked)
    # sql2 = "SELECT us.uid, us.first_name, us.last_name, email, us.password" \
    # " FROM user_details AS us"
    # loginPage = pd.read_sql(sql2, conn)
    # print(loginPage)

    #Connects to the database and the cursor which stores the data as a dictionary rather than a standard tuple
    #read as "email: test@email.com", "password: <encoded sha2 password>"
    connect = getConn()
    cursor = connect.cursor(dictionary=True)

    #fetching the email from the database
    cursor.execute("SELECT * FROM user_details WHERE email = %s", (email,))
    user = cursor.fetchone()

    #closing the connection and the cursor just for cleanup
    cursor.close()
    connect.close()

    if not user:
        return False
    
    #Code for the password verification before adding sha2 encryption to the database
    #print(f"DB password: '{user['password']}'")
    #print(f"Entered Password: '{password}'")
    #return user["password"] == password

    #used hashlib to hash the other inputted password and concatenated it with the users salt using sha-256 then matched it with the hashed password in the database
    #If both encrypted passwords match then the login attempt will be successful
    matchpw = hashlib.sha256((password + user["salt"]).encode("utf-8")).hexdigest()
    return matchpw == user["password"]
    # return user["password"] == password





# Save Function for saving documents 
def saveDocument(file_name, file_path, file_type, file_size):

    connect = getConn()
    cursor = connect.cursor()

    sql = """
    INSERT INTO document_details
    (job_name, date_created, file_path, docu_type, docu_size, ai_restored)
    VALUES (%s, CURDATE(), %s,%s, %s, %s)
    """

    values = (
        file_name,
        file_path,
        file_type,
        file_size,
        False
    )

    cursor.execute(sql, values)

    connect.commit()

    cursor.close()
    connect.close()


# Function to GET the documents 
def getDocuments():
    connect = getConn()
    cursor = connect.cursor(dictionary=True)

    cursor.execute("""
                   SELECT 
                        jid,
                        job_name,
                        file_path,
                        docu_type,
                        docu_size,
                        date_created,
                        is_favorite
                   FROM document_details
                   """)
    
    documents = cursor.fetchall()

    cursor.close()
    connect.close()

    return documents
