# %%
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.utils import class_weight
from sklearn.model_selection import train_test_split

import os 
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator,load_img,img_to_array
from tensorflow.keras.applications import EfficientNetB2
from tensorflow.keras.applications.efficientnet import preprocess_input

# %%
data_dir = 'C:\\Users\\kaike\\Projeto-Final-IA\\images'
print (os.listdir(data_dir))

# %%
ischemia_path= data_dir+'/'+ 'Ischemia' +'/' + 'PNG'
bleeding_path= data_dir+'/'+ 'Bleeding' +'/' + 'PNG'
normal_path= data_dir+'/'+ 'Normal' +'/' + 'PNG'

# %%
normal_images = os.listdir(normal_path)
ischemia_images = os.listdir(ischemia_path)
bleeding_images = os.listdir(bleeding_path)

print(
    f"""
    Normal Images Count: {len(normal_images)}
    Ischemia Images Count: {len(ischemia_images)}
    Bleeding Images Count: {len(bleeding_images)}
    """
)

# %%
normal_images[0]

# %%
imgs=[]
label=[]

for img in normal_images:
    img_path=os.path.join(normal_path,img)
    imgs.append(img_path)
    label.append("Normal")

for img in ischemia_images:
    img_path=os.path.join(ischemia_path,img)
    imgs.append(img_path)
    label.append("Ischemia")

for img in bleeding_images:
    img_path=os.path.join(bleeding_path,img)
    imgs.append(img_path)
    label.append("Bleeding")

df=pd.DataFrame({"Image_path":imgs,"Label":label})
df.head()

# %%
df.tail()

# %%
for img in (df['Image_path'][0:8]):
    print(img)

# %%
from tqdm import tqdm
import cv2

plt.figure(figsize=(12, 6))  

for i,img in enumerate(tqdm(df['Image_path'][0:8])):
      # convert to RGB
     img = cv2.imread(img)
     img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

     plt.subplot(2,4,i+1)
     plt.imshow(img)
     plt.axis('off')
     plt.title(df['Label'][i])  

plt.show()

# %%
df[df['Label']=='Ischemia'].head(8)

# %%
plt.figure(figsize=(12, 6))  

for i,img in enumerate(tqdm(df['Image_path'][4427:4435])):
      # convert to RGB
     img = cv2.imread(img)
     img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

     plt.subplot(2,4,i+1)
     plt.imshow(img)
     plt.axis('off')
     plt.title("Ischemia") 

# %%
df[df['Label']=='Bleeding'].head(8)


# %%
plt.figure(figsize=(12, 6))  

for i,img in enumerate(tqdm(df['Image_path'][5557:5565])):
      # convert to RGB
     img = cv2.imread(img)
     img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

     plt.subplot(2,4,i+1)
     plt.imshow(img)
     plt.axis('off')
     plt.title("Bleeding") 
plt.show()

# %%
df['Label'].value_counts()

# %%
sns.countplot(data=df, x='Label')
plt.title("distribution of classes")
plt.show()

# %%
# CÉLULA 1: Divisão do DataFrame

from sklearn.model_selection import train_test_split

# Estratégia de divisão clara: 80% treino, 10% validação, 10% teste
# Primeiro, separamos 10% para o conjunto de teste
train_val_df, test_df = train_test_split(df, test_size=0.10, random_state=42, stratify=df['Label'])

# Do restante (90%), separamos 11.1% para validação, que equivale a ~10% do total
train_df, val_df = train_test_split(train_val_df, test_size=0.111, random_state=42, stratify=train_val_df['Label'])

print(f"Tamanho do DataFrame de Treino: {len(train_df)}")
print(f"Tamanho do DataFrame de Validação: {len(val_df)}")
print(f"Tamanho do DataFrame de Teste: {len(test_df)}")


# %%
# CÉLULA 2: PREPARAÇÃO DOS GERADORES DE DADOS (ADAPTADO PARA DENSENET)

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.utils import class_weight
import numpy as np

# <-- MUDANÇA: Importar o modelo DenseNet121 e sua função de pré-processamento
from tensorflow.keras.applications import DenseNet121
from tensorflow.keras.applications.densenet import preprocess_input

# <-- MUDANÇA: O tamanho padrão de entrada para DenseNet é 224x224
IMG_SIZE = (224, 224)
BATCH_SIZE = 32

# Usamos a função preprocess_input específica da DenseNet
datagen_kwargs = dict(preprocessing_function=preprocess_input)

train_datagen = ImageDataGenerator(**datagen_kwargs)
val_datagen = ImageDataGenerator(**datagen_kwargs)
test_datagen = ImageDataGenerator(**datagen_kwargs)

# Criação dos geradores de dados
train_generator = train_datagen.flow_from_dataframe(
    train_df, x_col='Image_path', y_col='Label',
    target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode='categorical'
)

val_generator = val_datagen.flow_from_dataframe(
    val_df, x_col='Image_path', y_col='Label',
    target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode='categorical'
)

test_generator = test_datagen.flow_from_dataframe(
    test_df, x_col='Image_path', y_col='Label',
    target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode='categorical',
    shuffle=False # Essencial para a avaliação final
)

# Cálculo dos pesos das classes para lidar com o desbalanceamento
class_weights = class_weight.compute_class_weight(
    'balanced', classes=np.unique(train_df['Label']), y=train_df['Label']
)
class_weight_dict = dict(enumerate(class_weights))
print(f"Pesos das classes: {class_weight_dict}")

# %%
# CÉLULA 3: CONSTRUÇÃO E TREINAMENTO DO MODELO DENSENET121

# <-- MUDANÇA: Carrega o modelo DenseNet121 pré-treinado na ImageNet
base_model_densenet = DenseNet121(
    include_top=False,
    weights='imagenet',
    input_shape=(224, 224, 3),
)


# %%
# --- FASE 1: EXTRAÇÃO DE CARACTERÍSTICAS (TREINAR APENAS O TOPO) ---
base_model_densenet.trainable = False # Congela o modelo base

# Adiciona as novas camadas de classificação
model_densenet = tf.keras.Sequential([
    base_model_densenet,
    tf.keras.layers.GlobalAveragePooling2D(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.3),
    tf.keras.layers.Dense(3, activation='softmax'),
])
model_densenet.summary()

# %%
print("--- Iniciando FASE 1: Treinamento do Topo (Rápido) ---")
model_densenet.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3), # Taxa de aprendizado maior
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Treina por 5 épocas apenas com o topo descongelado
history_phase1 = model_densenet.fit(
    train_generator,
    validation_data=val_generator,
    epochs=5,
    class_weight=class_weight_dict
)

# --- FASE 2: AJUSTE FINO (FINE-TUNING) ---
print("\n--- Iniciando FASE 2: Ajuste Fino de toda a rede (Lento e Cuidadoso) ---")
base_model_densenet.trainable = True # Descongela o modelo base

# Recompila com uma taxa de aprendizado muito baixa para não destruir os pesos
model_densenet.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5), # Taxa de aprendizado baixa é crucial!
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Continua o treinamento por mais épocas, começando de onde parou
history_phase2 = model_densenet.fit(
    train_generator,
    validation_data=val_generator,
    epochs=20, # Pode treinar por mais épocas no ajuste fino
    class_weight=class_weight_dict,
    initial_epoch=history_phase1.epoch[-1]
)

# %%
# Plot accuracy and loss curves
acc = history_phase2.history['accuracy']
val_acc=history_phase2.history['val_accuracy']
loss = history_phase2.history['loss']
val_loss = history_phase2.history['val_loss']

plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(acc, label='Training Accuracy')
plt.plot(val_acc, label='Validation Accuracy')
plt.legend(loc='lower right')
plt.title('Training and Validation Accuracy')

plt.subplot(1, 2, 2)
plt.plot(loss, label='Training Loss')
plt.plot(val_loss, label='Validation Loss')
plt.legend(loc='upper right')
plt.title('Training and Validation Loss')
plt.show()

# %%
val_loss,val_accuracy=model_densenet.evaluate(test_generator)
print(f"loss is {val_loss}, accuracy is {val_accuracy:.2f}%")

# %%
# CÉLULA DE ANÁLISE DETALHADA

from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

# É importante resetar o gerador de teste antes de fazer predições
# para garantir que a ordem das imagens e dos rótulos seja a mesma.
test_generator.reset()

# Fazer predições no conjunto de teste
predictions = model_densenet.predict(test_generator, steps=len(test_generator))

# Obter as classes preditas (o índice da maior probabilidade)
y_pred = np.argmax(predictions, axis=1)

# Obter as classes verdadeiras do gerador
y_true = test_generator.classes

# Obter os nomes das classes
class_names = list(test_generator.class_indices.keys())

# --- Relatório de Classificação ---
print("Relatório de Classificação Detalhado:")
print(classification_report(y_true, y_pred, target_names=class_names))

# --- Matriz de Confusão ---
print("\nMatriz de Confusão:")
cm = confusion_matrix(y_true, y_pred)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
plt.title('Matriz de Confusão')
plt.ylabel('Classe Verdadeira (True Label)')
plt.xlabel('Classe Prevista (Predicted Label)')
plt.show()


