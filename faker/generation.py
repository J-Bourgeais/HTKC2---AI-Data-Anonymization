from faker import Faker
fake = Faker()

fake.name()

fake.address()


fake.text()

for _ in range(3):
  print(fake.name())
  print(fake.address())
  
  
# python3 fk.py
# Timothy Mclaughlin
# 911 Lindsey Overpass Apt. 619
# Port Paulshire, MO 28224
# Benjamin Johnson
# 27430 Lewis Ferry
# Port Melvinbury, IN 10307
# Michelle Pitts
# 11634 Willie Brooks Suite 982
# Torresside, HI 49674