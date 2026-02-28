from cryptography.fernet import Fernet
import json
import os
import re
# key = Fernet.generate_key()

def load_data():
   try:
      with open("data.json","r") as f:
         data = json.load(f)
         return data
   except Exception:
         data={}
         return data

def save_data(data):
    with open("data.json","w") as f:
         json.dump(data,f)
    
def new_user(id,code):
    os.mkdir(str(id))
    key =(Fernet.generate_key())
    with open(f"{os.getcwd()}/{id}/key.key","wb") as f:
         f.write(key)
    data = load_data()
    data[id] = code
    save_data(data)    

def validate(code):
   if 4<=(len(code))<=6 :
       return True




def encrypt(file_path,id):
     data = load_data()
     with open(f"{id}/key.key","rb") as f:
         key = f.read()
     f = Fernet(key)
     with open(file_path,"rb") as orginal_file:
      orginal =  orginal_file.read()
      encrypted = f.encrypt(orginal)
     with open(file_path,"wb") as f:
      f.write(encrypted)
     return


def decrypt(file,id):
     with open(f"{id}/key.key","rb") as f:
         key = f.read()
     f =  Fernet(key)
     with open(f"{id}/{file}","rb") as encrypted_file:
         encrypted = encrypted_file.read()

     decrypted = f.decrypt(encrypted)
     with open(f"dump/{file}","wb") as f:
         f.write(decrypted)
     

