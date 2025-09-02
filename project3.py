import sqlite3
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

def only_numbers(char):
    return char.isdigit()

def only_letters(char):
    return char.isalpha() or char.isspace()

def validate_email(email):
    allowed_domains = ["@gmail.com", "@yahoo.com", "@hotmail.com","@outlook.com"]
    return any(email.endswith(domain) for domain in allowed_domains)
# Inserts passenger reservation data into the database and handles duplicate/time/class checks

def InsertData():
    Name = name_var.get()
    id = Id_var.get()
    passportnumber = Passportnumber_var.get()
    phonenumber = phone_var.get()
    Age = age_var.get()
    email = Email_var.get()
    flightclass = Flight_class_var.get()
    flighttime = time.get()
    flightname = flights.get()

    # Validate Name
    if not Name or not all(c.isalpha() or c.isspace() for c in Name):
        tk.messagebox.showwarning("Invalid Name", "Name must contain only letters and spaces.")
        return

    # Validate numeric fields
    if not id.isdigit() or not passportnumber.isdigit() or not phonenumber.isdigit() or not Age.isdigit():
        tk.messagebox.showwarning("Invalid Input", "ID, Passport number, Phone number, and Age must be numbers.")
        return

    # Validate Email
    if not validate_email(email):
        tk.messagebox.showwarning("Invalid Email", "Email must end with @gmail.com, @yahoo.com, or @hotmail.com or @outlook.com")
        return

    # Validate required fields
    if not flightclass or not flighttime or not flightname:
        tk.messagebox.showwarning("Missing Data", "Please fill all fields.")
        return

    # ...existing InsertData code...

    flights_database = sqlite3.connect("flights_data.db")
    data = flights_database.cursor()

    # Table creation
    data.execute("CREATE TABLE IF NOT EXISTS info  (Name TEXT , ID INTEGER , Passport_number INTEGER  , Phone_number INT , Age INT , Email TEXT , Flight_name TEXT , Flight_Class  TEXT, Flight_time TEXT )")

    # Check for same passenger with different flight time
    data.execute(
        "SELECT COUNT(*) FROM info WHERE Name=? AND ID=? AND Passport_number=? AND Phone_number=? AND Age=? AND Email=? AND Flight_name=? AND Flight_Class=? AND Flight_time!=?",
        (Name, id, passportnumber, phonenumber, Age, email, flightname, flightclass , flighttime)
    )
    change_time_count = data.fetchone()[0]
    if change_time_count > 0:
        answer = tk.messagebox.askyesno("Change Flight Time", "You already have a reservation for this flight with a different time. Do you want to change your flight time?")
        if answer:
            # Update the flight time for this passenger
            data.execute(
                "UPDATE info SET Flight_time=? WHERE Name=? AND ID=? AND Passport_number=? AND Phone_number=? AND Age=? AND Email=? AND Flight_name=? AND Flight_Class=?",
                (flighttime, Name, id, passportnumber, phonenumber, Age, email, flightname,flightclass)
            )
            flights_database.commit()
            flights_database.close()
            tk.messagebox.showinfo("Success", "Your flight time has been updated!")
            return
        else:
            flights_database.close()
            return

     # Check for same passenger with different flight class
    data.execute(
        "SELECT COUNT(*) FROM info WHERE Name=? AND ID=? AND Passport_number=? AND Phone_number=? AND Age=? AND Email=? AND Flight_name=? AND Flight_Class!=? AND Flight_time=?",
        (Name, id, passportnumber, phonenumber, Age, email, flightname, flightclass , flighttime)
    )
    change_time_count = data.fetchone()[0]
    if change_time_count > 0:
        answer = tk.messagebox.askyesno("Change Flight Class", "You already have a reservation for this flight with a different Class. Do you want to change your flight class?")
        if answer:
            # Update the flight time for this passenger
            data.execute(
                "UPDATE info SET Flight_Class=? WHERE Name=? AND ID=? AND Passport_number=? AND Phone_number=? AND Age=? AND Email=? AND Flight_name=? AND Flight_time=?",
                (flightclass, Name, id, passportnumber, phonenumber, Age, email, flightname,flighttime)
            )
            flights_database.commit()
            flights_database.close()
            tk.messagebox.showinfo("Success", "Your flight class has been updated!")
            return
        else:
            flights_database.close()
            return
    

    # Check for duplicated unique data
    data.execute(
        "SELECT COUNT(*) FROM info WHERE  ID=? OR Passport_number=? OR Phone_number=?  OR Email=? ",
        ( id, passportnumber, phonenumber,  email )
    )
    duplicate_count = data.fetchone()[0]
    if duplicate_count > 0:
        tk.messagebox.showwarning("warning","This data has already reserved!")
        flights_database.close()
        return

    # Limit per flight per time
    data.execute("SELECT COUNT(*) FROM info WHERE Flight_name = ? AND Flight_time = ? AND Flight_Class=?", (flightname, flighttime,flightclass))
    row_count = data.fetchone()[0]
    if row_count >= 2:
        tk.messagebox.showinfo("Limit reached", f"Maximum number of reservations reached for {flightname} at {flightclass} at {flighttime}.")
        flights_database.close()
        return

    # Insert new reservation
    data_tuple = (Name , id , passportnumber, phonenumber, Age, email, flightname,flightclass, flighttime )
    data.execute("INSERT INTO info VALUES (?,?,?,?,?,?,?,?,?)", data_tuple)

    flights_database.commit()
    flights_database.close()
    tk.messagebox.showinfo("Success", "Your reservation has been submitted!")

# Delete a current reservation
def delete_reservation():
    selected_item = tree.focus()
    if not selected_item:
        tk.messagebox.showwarning("Warning", "Please select a reservation to delete.")
        return
    values = tree.item(selected_item, "values")
    # Assuming 'ID' is unique for each reservation
    reservation_id = values[1]  # ID is the second column (index 1)
    flights_database = sqlite3.connect("flights_data.db")
    data = flights_database.cursor()
    data.execute("DELETE FROM info WHERE ID=?", (reservation_id,))
    flights_database.commit()
    flights_database.close()
    tree.delete(selected_item)
    tk.messagebox.showinfo("Deleted", "Reservation deleted successfully.") 

#check the reservations list
def check():
        global topwindow3
        topwindow3 = tk.Toplevel(topwindow2)
        flights_database = sqlite3.connect("flights_data.db")
        data = flights_database.cursor()
        data.execute("SELECT * FROM info")
        rows = data.fetchall()
        flights_database.close()

 # If no reservations, show a message
        if not rows:
         tk.Label(topwindow3, text="No reservations found.", font=("Arial", 14)).pack(pady=20)
         return
    # Create a treeview to display the data in tabular form
        columns = ["Name", "ID", "Passport_number", "Phone_number", "Age", "Email", "Flight_name", "Flight_Class", "Flight_time"]
        global tree
        tree = ttk.Treeview(topwindow3, columns=columns, show="headings")
        for col in columns:
         tree.heading(col, text=col)
         tree.column(col, width=120)
        for row in rows:
         tree.insert("", "end", values=row)
         tree.pack(expand=True, fill="both", padx=10, pady=10)
         deletebutton = tk.Button(topwindow3,text = "delete selected reservation",command = delete_reservation)
        deletebutton.pack(pady= 10)


#Show reservations and deal with them
def show():
    global topwindow2
    topwindow2 = tk.Toplevel(root)
    global showlabel
    showlabel = tk.Label(topwindow2,text = "update reservation list").pack(pady = 10)
    checkbutton = tk.Button(topwindow2,text = "check for reservation",command = check)
    checkbutton.pack()
    


# Updates available flight times and halls when a flight is selected

def choosetime(event):
    choosed_flight = flights.get()

    if choosed_flight == "Cairo to Dubai" :
        time["values"] = ["9am at Hall no.1","12pm at Hall no.3","3pm at Hall no.5","8pm at Hall no.4"]

    elif choosed_flight == "Cairo to London" :
        time["values"] = ["7am at Hall no.2","11am at Hall no.4","5pm at Hall no.6","10pm at Hall no.1"]  
    
    elif choosed_flight == "Cairo to Newyork":
        time["values"] = ["4am at Hall no.3","8am at Hall no.5","1pm at Hall no.4","7pm at Hall no.1"]
    else:
        time["values"] = ["10am at Hall no.4","2pm at Hall no.1","6pm at Hall no.2","11pm at Hall no.6"]    

############################################


# Opens the booking window for user to enter reservation details

def top():
    global topwindow
    topwindow = tk.Toplevel(root)
    
    global label2
    label2 = tk.Label(topwindow,text = "choose your flight").pack(pady = 10)

    global flights
    flights = ttk.Combobox(topwindow , values = ["Cairo to Dubai","Cairo to London","Cairo to Ryadh","Cairo to Newyork"])
    flights.bind('<<ComboboxSelected>>', choosetime)
    flights.pack(pady = 10)

    vcmd_num = (topwindow.register(only_numbers),'%S')
    vcmd_alpha = (topwindow.register(only_letters),'%S')

    global name_label
    global name_var
    name_label = tk.Label(topwindow, text = "Enter your name").pack(pady = 10)
    name_var = tk.StringVar()
    name = tk.Entry(topwindow, textvariable= name_var, validate='key', validatecommand=vcmd_alpha)
    name.pack(pady = 10)
    global ID_label
    global Id_var

    

    ID_label = tk.Label(topwindow, text = "Enter your ID").pack(pady = 10)
    Id_var = tk.StringVar()
    ID = tk.Entry(topwindow, textvariable=Id_var, validate='key', validatecommand=vcmd_num)
    ID.pack(pady = 10)
    global Passportnumber_label
    global Passportnumber_var
    Passportnumber_label = tk.Label(topwindow, text = "Enter your Passport number").pack(pady = 10)
    Passportnumber_var = tk.StringVar()
    Passportnumber = tk.Entry(topwindow, textvariable=Passportnumber_var, validate='key', validatecommand=vcmd_num)
    Passportnumber.pack(pady = 10)

    global phonenumber_label
    global phone_var
    phonenumber_label = tk.Label(topwindow, text = "Enter your phone number").pack(pady = 10)
    phone_var = tk.StringVar()
    phone_number = tk.Entry(topwindow, textvariable=phone_var, validate='key', validatecommand=vcmd_num)
    phone_number.pack(pady = 10)
    global age_label
    global age_var
    age_label = tk.Label(topwindow, text = "Enter your age").pack(pady = 10)
    age_var = tk.StringVar()
    age = tk.Entry(topwindow , textvariable = age_var, validate='key', validatecommand=vcmd_num)
    age.pack(pady = 10)

    global Email_label
    global Email_var
    Email_label = tk.Label(topwindow, text = "Enter your Email").pack(pady = 10)
    Email_var = tk.StringVar()
    Email = tk.Entry(topwindow , textvariable = Email_var)
    Email.pack(pady = 10)

    global Flight_class
    global Flight_class_var
    global Flight_class_label
    Flight_class_label = tk.Label(topwindow,text = "choose the class").pack(pady= 10)
    Flight_class_var= tk.StringVar()
    Flight_class = ttk.Combobox(topwindow, values= ["First Class","Business Class","Premium Economy Class","Economy Class"], textvariable=Flight_class_var)
    Flight_class.pack(pady=10)

    global time_label
    time_label = tk.Label(topwindow,text = "choose flight time").pack(pady = 10)
    global time
    time = ttk.Combobox(topwindow)
    time.pack(pady = 10)
    book = tk.Button(topwindow,text = "Book", command = InsertData)
    book.pack(pady = 10)
    
#######################

root = tk.Tk()
root.title("flight reservations system")

label = tk.Label(root,text = "welcome to our website", font= ("Arial", 20)).grid(row = 0,column = 0,pady = 10, columnspan=2)
enter = tk.Button(root , text = "Start booking", command = top, width=40, height=5)
enter.grid(row = 2,column = 0,pady = 10)
show = tk.Button(root,text = "Show reservations", width = 40, height = 5, command = show)
show.grid(row=2,column=1,pady = 10,padx = 10)

Appimage = tk.PhotoImage(file=r"C:\Users\TUF\Downloads\ChatGPT Image Sep 1, 2025, 05_21_35 PM.png")
Appimage = Appimage.subsample(2,2)
img_label = tk.Label(root, image=Appimage,)
img_label.image = Appimage  # Prevent garbage collection
img_label.grid(row=1,padx = 500,pady = 10,columnspan = 2)
root.mainloop()