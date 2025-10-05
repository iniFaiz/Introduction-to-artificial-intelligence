import random

# Data mata kuliah: [kode, jumlah mahasiswa, dosen]
courses = [
    ["CS101", 30, "Prof. Ada"],
    ["CS201", 25, "Prof. Babbage"],
    ["CS301", 20, "Prof. Turing"],
    ["CS401", 30, "Prof. Turing"],
    ["MA101", 35, "Prof. Ada"],
    ["MA201", 35, "Prof. Babbage"],
    ["PHY101", 30, "Prof. Curie"],
    ["PHY201", 40, "Prof. Curie"],
    ["PHY301", 30, "Prof. Nigga"],
    ["ENG101", 20, "Prof. Shakespeare"],

]

# Data ruangan: [nama, kapasitas]
rooms = [
    ["Room101", 30],
    ["Room202", 40],
]

# Jadwal waktu
time_slots = ['Mon 9-11', 'Mon 11-1', 'Tue 9-11', 'Tue 11-1', 'Wed 9-11']

# Schedule direpresentasikan sebagai list of list
# Setiap elemen: [course_index, room_index, time_slot_index]

def create_random_schedule(): # Buat jadwal random
    schedule = []
    for i in range(len(courses)):
        room_idx = random.randint(0, len(rooms) - 1)
        time_idx = random.randint(0, len(time_slots) - 1)
        schedule.append([i, room_idx, time_idx])
    return schedule


def calculate_fitness(schedule): # Hitung fitness
    fitness = 1.0
    penalty = 0.0
    
    # Kelompokkan berdasarkan waktu
    time_groups = {}
    for gene in schedule:
        course_idx, room_idx, time_idx = gene
        time_slot = time_slots[time_idx]
        if time_slot not in time_groups:
            time_groups[time_slot] = []
        time_groups[time_slot].append(gene)
    
    # Cek constraint untuk setiap waktu
    for time_slot, genes in time_groups.items():
        # Constraint 1: Kapasitas ruangan cukup
        for gene in genes:
            course_idx, room_idx, time_idx = gene
            if courses[course_idx][1] > rooms[room_idx][1]:
                penalty += 0.1
        
        # Constraint 2: Tidak ada konflik ruangan
        rooms_used = set()
        for gene in genes:
            room_idx = gene[1]
            if room_idx in rooms_used:
                penalty += 0.2
            rooms_used.add(room_idx)
        
        # Constraint 3: Tidak ada konflik dosen
        profs_used = set()
        for gene in genes:
            course_idx = gene[0]
            prof = courses[course_idx][2]
            if prof in profs_used:
                penalty += 0.3
            profs_used.add(prof)
    
    fitness -= penalty
    return max(0.0, fitness)

# Genetic Algorithm Operators
def selection(population): #Pilih individu terbaik dari tournament
    
    tournament = random.sample(population, 3)
    return max(tournament, key=lambda x: x[1])

def crossover(parent1, parent2): #Crossover satu titik
    point = random.randint(1, len(courses) - 1)
    child1 = parent1[0][:point] + parent2[0][point:]
    child2 = parent2[0][:point] + parent1[0][point:]
    return child1, child2

def mutate(schedule, mutation_rate=0.15): # Mutasi dengan mengubah ruangan atau waktu
    new_schedule = []
    for gene in schedule:
        if random.random() < mutation_rate:
            course_idx = gene[0]
            if random.random() < 0.5:
                # Ubah ruangan
                room_idx = random.randint(0, len(rooms) - 1)
                time_idx = gene[2]
            else:
                # Ubah waktu
                room_idx = gene[1]
                time_idx = random.randint(0, len(time_slots) - 1)
            new_schedule.append([course_idx, room_idx, time_idx])
        else:
            new_schedule.append(gene[:])
    return new_schedule

# Genetic Algorithm Main Loop
def genetic_algorithm(pop_size=50, generations=100): # Algoritma Genetika untuk penjadwalan
    # Populasi: [(schedule, fitness), ...]
    population = []
    for _ in range(pop_size):
        schedule = create_random_schedule()
        fitness = calculate_fitness(schedule)
        population.append((schedule, fitness))
    
    best_schedule = None
    best_fitness = 0.0
    
    print(f"\nMenjalankan GA dengan {generations} generasi...")
    print("=" * 60)
    
    for gen in range(generations):
        # Sort berdasarkan fitness
        population.sort(key=lambda x: x[1], reverse=True)
        
        # Simpan yang terbaik
        if population[0][1] > best_fitness:
            best_fitness = population[0][1]
            best_schedule = [gene[:] for gene in population[0][0]]
        
        # Print progress setiap 1 generasi
        if gen % 1 == 0 or gen == generations - 1:
            avg_fitness = sum(x[1] for x in population) / len(population)
            print(f"Gen {gen:3d} | Best: {best_fitness:.4f} | Avg: {avg_fitness:.4f}")
        
        # Cek apakah sudah sempurna
        if best_fitness >= 1.0:
            print(f"\nSolusi sempurna ditemukan di generasi {gen}!")
            break
        
        # Buat populasi baru
        new_population = []
        
        # Elitism - simpan 5 terbaik
        for i in range(5):
            schedule_copy = [gene[:] for gene in population[i][0]]
            new_population.append((schedule_copy, population[i][1]))
        
        # Generate sisanya
        while len(new_population) < pop_size:
            # Selection
            parent1 = selection(population)
            parent2 = selection(population)
            
            # Crossover
            child1, child2 = crossover(parent1, parent2)
            
            # Mutation
            child1 = mutate(child1)
            child2 = mutate(child2)
            
            # Evaluasi fitness
            fitness1 = calculate_fitness(child1)
            fitness2 = calculate_fitness(child2)
            
            new_population.append((child1, fitness1))
            if len(new_population) < pop_size:
                new_population.append((child2, fitness2))
        
        population = new_population
    
    print("=" * 60)
    return best_schedule, best_fitness

# Tampilkan Hasil
def display_schedule(schedule, fitness): # Tampilkan jadwal dengan format yang mudah dibaca
    print(f"\n--- Jadwal Final (Fitness: {fitness:.4f}) ---")
    # Urutkan berdasarkan waktu dan ruangan
    schedule_with_data = []
    for gene in schedule:
        course_idx, room_idx, time_idx = gene
        schedule_with_data.append((time_slots[time_idx], rooms[room_idx][0], courses[course_idx]))
    
    schedule_with_data.sort()
    
    for time_slot, room_name, course in schedule_with_data:
        print(f"{time_slot:10} | {room_name:10} | {course[0]:6} ({course[1]:2} mhs) | {course[2]}")

    # Verifikasi jadwal
    print("\n--- Verifikasi Jadwal ---")
    verify_constraints(schedule)

def verify_constraints(schedule): # Verifikasi jadwal
    violations = []
    
    # Kelompokkan berdasarkan waktu
    time_groups = {}
    for gene in schedule:
        course_idx, room_idx, time_idx = gene
        time_slot = time_slots[time_idx]
        if time_slot not in time_groups:
            time_groups[time_slot] = []
        time_groups[time_slot].append(gene)
    
    for time_slot, genes in time_groups.items():
        # Cek kapasitas ruangan
        for gene in genes:
            course_idx, room_idx, time_idx = gene
            if courses[course_idx][1] > rooms[room_idx][1]:
                violations.append(f"Kapasitas ruangan: {courses[course_idx][0]} "
                                f"({courses[course_idx][1]} mhs) di {rooms[room_idx][0]} "
                                f"(kapasitas: {rooms[room_idx][1]})")
        
        # Cek konflik ruangan
        rooms_used = {}
        for gene in genes:
            room_idx = gene[1]
            room_name = rooms[room_idx][0]
            if room_name in rooms_used:
                violations.append(f"Konflik ruangan {time_slot}: {room_name} "
                                f"untuk {courses[gene[0]][0]} dan "
                                f"{courses[rooms_used[room_name]][0]}")
            else:
                rooms_used[room_name] = gene[0]
        
        # Cek konflik dosen
        profs_used = {}
        for gene in genes:
            course_idx = gene[0]
            prof = courses[course_idx][2]
            if prof in profs_used:
                violations.append(f"Konflik dosen {time_slot}: {prof} "
                                f"mengajar {courses[course_idx][0]} dan "
                                f"{courses[profs_used[prof]][0]}")
            else:
                profs_used[prof] = course_idx
    
    if violations:
        print("Pelanggaran ditemukan:")
        for v in violations:
            print(v)
    else:
        print("Tidak ada pelanggaran! Semua constraint terpenuhi.")

if __name__ == "__main__":
    # Jalankan algoritma genetika
    best_schedule, best_fitness = genetic_algorithm(
        pop_size=50,
        generations=100
    )
    
    # Tampilkan hasil
    display_schedule(best_schedule, best_fitness)
