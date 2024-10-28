import numpy as np
import pandas as pd
#---Direccion del archivo CSV con los datos a procesar---
#home\data\documents\config_eye.csv

#---Dirección donde se guardará el archivo CSV con los resultados---
#home/data/documents/processed_average.csv

class CSVProcessor:
    def __init__(self, file_path, output_path):
        self.file_path = file_path
        self.output_path = output_path

    def load_data(self):
        try:
            # Carga el archivo CSV sin encabezados
            data = pd.read_csv(self.file_path, header=None)  # header=None para no considerar la primera fila como encabezado
            # Convierte a numérico, convierte errores a NaN
            data[0] = pd.to_numeric(data[0], errors='coerce')
            return data
        except Exception as e:
            print(f"Error al cargar el archivo CSV: {e}")
            return None

    def process_data(self, percentage_to_remove):
        # el parametro es el porcentaje de datos a eliminar
        data = self.load_data()
        if data is not None:

            # ordena los datos y eliminar los valores nulos
            column_data = data[0].dropna().sort_values()

            # calcula el número de elementos a eliminar
            remove_count = int(len(column_data) * (percentage_to_remove / 100))

            # Filtrar los datos eliminando el porcentaje mayor
            filtered_data = column_data[:-remove_count]

            # Calcular la media
            mean_value = np.mean(filtered_data)

            # Guardar los resultados en un archivo CSV
            self.save_results(mean_value)
            return mean_value
        else:
            print("No se pudo procesar el archivo.")
            return None

    def save_results(self, mean_value):
        try:
            # Guarda el resultado en formato CSV con el encabezado "promedio"
            pd.DataFrame({"promedio": [mean_value]}).to_csv(self.output_path, index=False)
            print(f"Resultados guardados en {self.output_path}") # Mensaje de prueba
        except Exception as e:
            print(f"Error al guardar los resultados: {e}")


# Prueba de la clase CSVProcessor
# processor = CSVProcessor("home/data/documents/config_eye.csv", "home/data/documents/processed_average.csv")

# Procesar los datos y obtener la media, pasarle el porcentaje a eliminar
#mean_value = processor.process_data(10) 
#print(f"La media después de procesar los datos es: {mean_value}")

