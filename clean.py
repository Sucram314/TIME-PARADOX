import os
import shutil

path = os.getcwd()
stuff = next(os.walk("."))[1]

for x in stuff:
    cur = path+"\\"+x+"\\frames"
    if input(f"Are you sure you want to delete {cur}? [y]: ") == "y":
        shutil.rmtree(cur,ignore_errors=True)
        os.makedirs(cur)

    cur = path+"\\"+x+"\\"+x+".mp4"
    if input(f"Are you sure you want to delete {cur}? [y]: ") == "y":
        try: 
            os.remove(cur)
        except:
            pass