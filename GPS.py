import streamlit as st
from streamlit_folium import st_folium
import pandas as pd
import numpy as np
import folium #On myös muita karttakirjastoja
import matplotlib.pyplot as plt
from scipy.signal import butter,filtfilt

# Streamlit komento: streamlit run https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/GPS.py

#Laskettavat objektit:

# Askeleiden määrä suodatuksen mukaan
df = pd.read_csv('https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/Data/AskelData.csv')

def butter_lowpass_filter(data, cutoff, fs, nyq, order):
    normal_cutoff = cutoff / nyq
    # Get the filter coefficients
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    y = filtfilt(b, a, data)
    return y


#Filtterien parametrit

T = np.max(df['Time (s)']) - np.min(df['Time (s)'])  #Koko datan kesto

n = len(df['Time (s)']) #Datapisteiden lukumäärä

f_s = n/T  #Näytteenottotaajuus (olettaen vakioksi)

nyq = f_s/2 #Nyqvistin taajuus

order = 3 #Kertaluku

cutoff = 1/0.4 #Cutt-off taajuus. 

df['acc_filt'] = butter_lowpass_filter(df['Linear Acceleration y (m/s^2)'], cutoff, f_s, nyq, order)

df['acc_diff'] = df['acc_filt'].diff() #Peräkkäisten arvojen erotus

askel = 0
for i in range(n-1): 
    if df['acc_filt'].iloc[i]/df['acc_filt'].iloc[i+1] < 0:
        askel = askel + 1

#Jokaiseen askeleeseen liittyy kaksi huippua (minimi ja maksimi) ja kaksi nollan ylitystä (täysi funktion jakso)
askel= int(askel/2)




# Askeleiden määrä Fourier-muunoksen mukaan

df = pd.read_csv('https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/Data/AskelData.csv')
s = df['Linear Acceleration y (m/s^2)']

# aika
t = df['Time (s)']
time_interval = (np.max(t) - np.min(t))
N = len(s)
dt = time_interval/(N-1) # Oletetaan vakioksi 

fourier = np.fft.fft(s,N)
psd = fourier*np.conj(fourier)/N
freq = np.fft.fftfreq(N,dt)

L = np.arange(1,np.floor(N/2),dtype = 'int')
f_max = freq[L][psd[L].real == np.max(psd[L].real)] # Taajuus, jolla teho on kaikkein suurin (Näkyy myös kuvaajasta), eli askelluksen dominoiva taajuus
T = 1/f_max # # Askeleeseen kuluva aika

askeleet = time_interval * f_max
faskel = np.round(askeleet)


#Kokonaismatka

from math import radians, cos, sin, asin, sqrt
df = pd.read_csv('https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/Data/GPS_data.csv')

def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    # formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371 # radius in kilopmeters
    return c * r

df['distance_calc'] = np.zeros(len(df))

#Lasketaan havaintopisteiden välimatkat for-looppia käyttäen

for i in range(len(df)-1):
    lon_1 = df['Longitude (°)'][i]
    lon_2 = df['Longitude (°)'][i+1]
    lat_1 = df['Latitude (°)'][i]
    lat_2 = df['Latitude (°)'][i+1]
    df.loc[i+1,'distance_calc']  =haversine(lon_1, lat_1, lon_2, lat_2) # Peräkkäisten pisteiden välimatka

#Lasketaan kokonaismatka

total_distance = df['distance_calc'].sum()

# Lasketaan Keskinopeus

Velocity = (total_distance * 1000 / df['Time (s)'].max())

# Askelpituus || Tässä käytin Fourier-muunnoksen askel määrää, koska se oli tarkempi 

askelpituus = np.round(((total_distance * 1000) / faskel) * 100) # muutetaan total_distance metreiksi * 1000 ja sitten senttimetreiksi * 100




st.title('Päivä liikunta')
st.write(f"Askelmäärä laskettuna suodatuksen avulla: {askel}  askelta")
st.write(f"Askelmäärä laskettuna Fourier-suodatuksen avulla: {faskel} askelta")
st.write(f"Keskinopeus: {Velocity:.1f} m/s")
st.write(f"Kokonaismatka: {total_distance:.2f} km")
st.write(f"Askelpituus on {askelpituus} cm")


st.title('Suodaten kiihtyvyysdatan y-komponentti')

df = pd.read_csv('https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/Data/AskelData.csv')
def butter_lowpass_filter(data, cutoff, fs, nyq, order):
    normal_cutoff = cutoff / nyq
    # Get the filter coefficients
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    y = filtfilt(b, a, data)
    return y

#Filtterien parametrit
T = np.max(df['Time (s)']) - np.min(df['Time (s)'])  #Koko datan kesto
n = len(df['Time (s)']) #Datapisteiden lukumäärä
f_s = n/T  #Näytteenottotaajuus (olettaen vakioksi)
nyq = f_s/2 #Nyqvistin taajuus
order = 3 #Kertaluku
cutoff = 1/0.4 #Cutt-off taajuus. 

df['acc_filt'] = butter_lowpass_filter(df['Linear Acceleration y (m/s^2)'], cutoff, f_s, nyq, order)

fig, ax = plt.subplots(figsize=(20,15))
plt.plot(df['Time (s)'],df['acc_filt'])
plt.xlabel('Aika [s]')
plt.ylabel("Kiihtyvyys [m/$s^2$]")
plt.axis([0,550,-20,20])
plt.legend()
st.pyplot(fig)

st.title('Tehospektri')

#Teho spektri ja askeleet Fourier analyysin avulla
# Signaali
s = df['Linear Acceleration y (m/s^2)']
# aika
t = df['Time (s)']


#Fourier-muunnos ja tehospektri
time_interval = (np.max(t) - np.min(t))
N = len(s)
dt = time_interval/(N-1) # Oletetaan vakioksi 
fourier = np.fft.fft(s,N)
psd = fourier*np.conj(fourier)/N
freq = np.fft.fftfreq(N,dt)
L = np.arange(1,np.floor(N/2),dtype = 'int')

fig, ax = plt.subplots(figsize=(12,4))
plt.plot(freq[L],psd[L].real)
plt.axis([0,8,0,40000])
plt.xlabel('Taajuus')
plt.ylabel('Teho')
plt.title('Kävelymittauksen Tehospektri')
st.pyplot(fig)

f_max = freq[L][psd[L].real == np.max(psd[L].real)] # Taajuus, jolla teho on kaikkein suurin (Näkyy myös kuvaajasta), eli askelluksen dominoiva taajuus
T = 1/f_max # # Askeleeseen kuluva aika
askeleet = time_interval * f_max

askel = np.round(askeleet)

st.title('Karttakuva')
df = pd.read_csv('https://raw.githubusercontent.com/Jermu0/Soveltava-Ma-ja-Fy-Ohjelmoinnissa-2026-Syksy/refs/heads/main/Data/GPS_data.csv')

#Rajoitetaan epätarkkaa dataa pois
df = df[df['Horizontal Accuracy (m)'] < 6]
df = df.reset_index(drop = True) #Lasku kohdassa 
lat1 = df['Latitude (°)'].mean()
lon1 = df['Longitude (°)'].mean()
my_map = folium.Map(location = [lat1,lon1],zoom_start=15)
folium.PolyLine(df[['Latitude (°)','Longitude (°)']],color='blue',weight = 3.5, opacity= 1).add_to(my_map)#Reitti 

st_map = st_folium(my_map,width=700, height= 450)

#Ajetaan terminaalissa: streamlit run GPS.py
