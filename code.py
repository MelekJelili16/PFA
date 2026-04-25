"""
Projet d'Automatisation des Ventes
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
import os
from datetime import datetime

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analyse_ventes.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def generer_fichier_ventes(nom_fichier='ventes.csv'):
    """Génère un fichier CSV de test"""
    logger.info(f"Début de la génération du fichier {nom_fichier}")
    
    donnees = {
        'ID': [101, 102, 103, 104, 105],
        'Prix': [15.0, 25.0, 10.0, 30.0, 12.5],
        'Quantité': [3, 2, 5, 4, 6],
        'Remise': [10, 5, 0, 15, 8]
    }
    
    df = pd.DataFrame(donnees)
    df.to_csv(nom_fichier, index=False, encoding='utf-8')
    logger.info(f"✅ Fichier '{nom_fichier}' généré")
    return df


def valider_donnees(df):
    """Valide les données avant calcul"""
    logger.info("Validation des données...")
    
    # Vérification des colonnes
    colonnes_requises = ['ID', 'Prix', 'Quantité', 'Remise']
    for col in colonnes_requises:
        if col not in df.columns:
            logger.error(f"Colonne manquante : {col}")
            return False
    
    # Vérification des valeurs
    if (df['Prix'] < 0).any():
        logger.error("Prix négatifs détectés")
        return False
    
    if (df['Quantité'] < 0).any():
        logger.error("Quantités négatives détectées")
        return False
    
    # Correction des remises invalides
    if (df['Remise'] < 0).any() or (df['Remise'] > 100).any():
        logger.warning("Remises invalides détectées - Correction automatique")
        df.loc[df['Remise'] < 0, 'Remise'] = 0
        df.loc[df['Remise'] > 100, 'Remise'] = 100
    
    logger.info("✅ Données validées")
    return True


def analyser_ventes(df):
    """Analyse les ventes et calcule les indicateurs"""
    logger.info("Début de l'analyse")
    
    df_analyse = df.copy()
    
    # Calculs
    df_analyse['CA_Brut'] = df_analyse['Prix'] * df_analyse['Quantité']
    df_analyse['CA_Net'] = df_analyse['CA_Brut'] * (1 - df_analyse['Remise'] / 100)
    df_analyse['TVA'] = df_analyse['CA_Net'] * 0.20
    
    # Totaux
    ca_total = df_analyse['CA_Net'].sum()
    
    # Produit le plus rentable
    idx_max = df_analyse['CA_Net'].idxmax()
    id_max_benefice = int(df_analyse.loc[idx_max, 'ID'])
    max_benefice = df_analyse.loc[idx_max, 'CA_Net']
    
    # Export
    df_analyse.to_csv('resultats_final.csv', index=False, encoding='utf-8')
    logger.info(f"💰 CA Total : {ca_total:.2f} €")
    logger.info(f"🏆 Produit le plus rentable : ID {id_max_benefice}")
    
    return df_analyse, ca_total, id_max_benefice, max_benefice


def create_graphiques(df_analyse):
    """Génère des graphiques (bonus)"""
    try:
        plt.style.use('seaborn-v0_8-darkgrid')
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Graphique à barres
        produits = df_analyse['ID'].astype(str)
        bars = ax1.bar(produits, df_analyse['CA_Net'], color='steelblue', edgecolor='black')
        ax1.set_xlabel('ID du Produit', fontsize=12)
        ax1.set_ylabel('CA Net (€)', fontsize=12)
        ax1.set_title('CA Net par Produit', fontsize=14, fontweight='bold')
        
        # Ajouter les valeurs
        for bar, val in zip(bars, df_analyse['CA_Net']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                     f'{val:.1f}€', ha='center', va='bottom', fontsize=10)
        
        # Camembert
        ax2.pie(df_analyse['CA_Net'], labels=produits, autopct='%1.1f%%',
                colors=plt.cm.viridis(range(len(df_analyse))))
        ax2.set_title('Répartition du CA Net', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('graphiques_ventes.png', dpi=150, bbox_inches='tight')
        plt.show()
        logger.info("✅ Graphiques générés")
        
    except Exception as e:
        logger.error(f"Erreur graphiques : {e}")


def main():
    """Fonction principale"""
    print("\n" + "="*60)
    print("🚀 PROJET : AUTOMATISATION DES VENTES")
    print(f"📅 Date : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("="*60)
    
    try:
        # Génération du fichier
        print("\n📁 ÉTAPE 1 : GÉNÉRATION DES DONNÉES")
        df = generer_fichier_ventes()
        
        # Validation
        print("\n🔍 ÉTAPE 2 : VALIDATION DES DONNÉES")
        if not valider_donnees(df):
            logger.error("Validation échouée")
            return
        
        # Analyse
        print("\n📊 ÉTAPE 3 : ANALYSE DES VENTES")
        df_analyse, ca_total, id_max, max_benef = analyser_ventes(df)
        
        # Affichage des résultats
        print("\n" + "="*60)
        print("📈 RÉSULTATS FINAUX")
        print("="*60)
        print(f"💰 CA Total : {ca_total:.2f} €")
        print(f"🏆 Produit le plus rentable : ID {id_max} ({max_benef:.2f} €)")
        
        # Graphiques
        print("\n📈 ÉTAPE 4 : GÉNÉRATION DES GRAPHIQUES")
        create_graphiques(df_analyse)
        
        print("\n" + "="*60)
        print("✅ Programme terminé avec succès !")
        print("="*60)
        
    except FileNotFoundError as e:
        logger.error(f"Fichier non trouvé : {e}")
        print(f"\n❌ Erreur : Le fichier spécifié n'existe pas.")
    except Exception as e:
        logger.error(f"Erreur fatale : {e}")
        print(f"\n❌ Une erreur inattendue s'est produite : {e}")
        raise


if __name__ == "__main__":
    main()