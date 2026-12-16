# Question 1

file=open("zone_4m.csv",'r')
contenu=file.read()
file.close()

lignes=contenu.split("\n")

points = []
for ligne in lignes[1:-1]:
    data=ligne.split(";")
    profondeur=float(data[2])
    points.append([float(data[0]), float(data[1]), profondeur])

print("5 premiers points")
print(points[:5])

# Question 2
count=0
for point in points:
    if point[2]<0:
        count+=1

print("\nPourcentage de terre émergée")
print (count/len(points)*100)

print("\nSurface émergée (m2)")
print(count*16)

# Question 3
from trace import trace_carte, trace_maree

#trace_carte(points)

# Question 4

h=4.1

points = []
for ligne in lignes[1:-1]:
    data=ligne.split(";")
    profondeur=float(data[2])+h
    points.append([float(data[0]), float(data[1]), profondeur])

#trace_carte(points)

count=0
for point in points:
    if point[2]<0:
        count+=1

print("\nPourcentage de terre émergée 2")
print (count/len(points)*100)

print("\nSurface émergée 2 (m2)")
print(count*16)


# Question 5
from numpy import pi, sin, cos, linspace
import matplotlib.pyplot as plt

h_max, h_min = 5.22, 0.92
amp = (h_max - h_min) / 2
moy = (h_max + h_min) / 2
T = 12                      # période en heures
phi = -pi / 2               # basse mer à t = 0

def hauteur_eau(t):
    return amp * sin(2 * pi * t / T + phi) + moy

t = linspace(0, 24, 1000)
h = hauteur_eau(t)

#trace_maree(hauteur_eau)

# Question 6
print("Il ne sera pas possible de passer de 4h à 8h puis de 16h à 20h.")

# Question 7
contenants=[200,150,80,30,30,15,12,14,8,3]
capacite_bateau=250

def planifier_voyages(liste_contenants,capacite):
    voyages=[[]]
    capacite_voyages=[capacite]
    for contenant in liste_contenants:
        numero_voyage=0
        while numero_voyage<len(voyages) and contenant>capacite_voyages[numero_voyage]:
            numero_voyage=numero_voyage+1
        if numero_voyage>=len(voyages):
            voyages.append([contenant])
            capacite_voyages.append(capacite-contenant)
        else:
            voyages[numero_voyage].append(contenant)
            capacite_voyages[numero_voyage]-=contenant
    return voyages   

print(planifier_voyages(contenants,capacite_bateau))

# Question 8
print(len(planifier_voyages(contenants,capacite_bateau)))
