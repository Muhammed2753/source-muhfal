prompt = "Hi\n"
prompt += "I am hear to give some list of mountains, rivers, etc\n"
print(prompt + '\n')
print("I go thus:")
print("Mountains:\nMt Everest, Mt Kilimanjaro, Mt Godwin-Austen, Mt Kangchenjunga, Mt Lhotse, Mt Makalu, Mt Cho Oyu, Mt Dhaulagiri, Mt Aconcagua, Mt Mckinley, Mt Annapurna.\n")
print("Rivers:\nNile River, Amazon River, Yangtze River, Mississippi–Missouri River, Yenisei River, Yellow River, Ob–Irtysh River, Paraná River, Congo River, Amur River")
print("Countries:\nNigeria, South Africa, China, USA, Russia, Brazil, Argentina, Central Africa Republic.") 
print("Cities:\nLagos, Abuja, Kano, Ibadan, Port Harcourt, Benin City, Kaduna, Maiduguri, Enugu, Jos")

print("Languages:")

available_cities = ['Hausa', 'Yoruba', 'Igbo', 'Fulani',
 'Kanuri', 'Tiv', 'Ibibio', 'Edo', 'Nupe', 'Gbagyi']
 
for cities in available_cities:
    print(cities)
print(len(available_cities))