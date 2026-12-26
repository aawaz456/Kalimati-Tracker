import glob

import pandas as pd

rename = {
    "आँप(कलकत्ते)": "Mango(Calcutte)",
    "आँप(चोसा)": "Mango(Chousa)",
    "आँप(दसहरी)": "Mango(Dushari)",
    "आँप(मालदह)": "Mango(Maldah)",
    "उखु": "Sugarcane",
    "किनु": "Kinnow",
    "केरा(भारतीय)": "Banana(Indian)",
    "केरा(हरियो)": "Banana(Green)",
    "कोइरालो": "Bauhania flower",
    "खरबुजा": "Musk Melon",
    "ग्याठ कोबी": "Knolkhol",
    "चाक्सी": "Chaksi",
    "झिगूनी": "Sponge Gourd",
    "तरबुजा(पाटे)": "Water Melon(Dotted)",
    "बन्दा(तराई)": "Cabbage(Terai)",
    "बन्दा(नरिवल)": "Cabbage",
    "मकै(हरियो)": "Maize",
    "हरियो मकै": "Maize",
    "रुख कटहर": "Jack Fruit",
    "लीच्ची(भारतीय)": "Litchi(Indian)",
    "लीच्ची(लोकल)": "Litchi(Local)",
    "सलगम": "Turnip A",
    "सुकेको प्याज (चाइनिज)": "Onion Dry (Chinese)",
    "Potato Red(Long)": "Potato Red",
}

# Update names.csv so future scrapes use English
names = pd.read_csv("names.csv")
extra = pd.DataFrame(rename.items(), columns=["site_name", "commodity"])
extra = extra[extra["site_name"] != "Potato Red(Long)"]
names = pd.concat([names, extra]).drop_duplicates("site_name", keep="last")
names["commodity"] = names["commodity"].replace(rename)
names.to_csv("names.csv", index=False, encoding="utf-8-sig")

# Fix the files already saved
for path in glob.glob("data/daily/*.csv"):
    df = pd.read_csv(path)
    df["commodity"] = df["commodity"].replace(rename)
    df.to_csv(path, index=False, encoding="utf-8-sig")

print("Done")