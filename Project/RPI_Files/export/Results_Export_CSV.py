import csv

class Exporter:

    def __init__(self,csv_path):
        self.csv_file = open(csv_path, mode="w", newline="")
        self.writer = csv.writer(self.csv_file)
        self.writer.writerow(["frame", "vehicule_number", "density_veh_m2", "vehicle_id", "speed_kmh"])

    def exporting_csv(self,frame_index,vehicule_number,density,speeds):
        for tid, spd in speeds.items():
            self.writer.writerow([frame_index, vehicule_number, round(density, 5), tid, spd])


    def close(self):
        self.csv_file.close()