"""
Projet d'Automatisation des Ventes
Traitement de fichiers CSV pour l'analyse des données de vente
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
import os
from datetime import datetime

# ============================================
# CONFIGURATION DU LOGGING
# ============================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analyse_ventes.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ============================================
# 1. GÉNÉRATION DU FICHIER ventes.csv
# ============================================

def generer_fichier_ventes(nom_fichier='ventes.csv'):
    """
    Génère un fichier CSV de test avec des données de ventes
    """
    logger.info(f"Début de la génération du fichier {nom_fichier}")
    
    # Données d'exemple
    donnees = {
        'ID': [101, 102, 103, 104, 105],
        'Prix': [15.0, 25.0, 10.0, 30.0, 12.5],
        'Quantité': [3, 2, 5, 4, 6],
        'Remise': [10, 5, 0, 15, 8]  # en pourcentage
    }
    
    df = pd.DataFrame(donnees)
    df.to_csv(nom_fichier, index=False, encoding='utf-8')
    
    logger.info(f"✅ Fichier '{nom_fichier}' généré avec succès !")
    print(f"\n📁 Fichier '{nom_fichier}' créé avec {len(df)} lignes de données")
    
    return df

def charger_fichier_ventes(nom_fichier='ventes.csv'):
    """
    Charge un fichier CSV existant ou le génère s'il n'existe pas
    """
    if os.path.exists(nom_fichier):
        logger.info(f"Chargement du fichier existant : {nom_fichier}")
        df = pd.read_csv(nom_fichier, encoding='utf-8')
        print(f"📂 Fichier '{nom_fichier}' chargé avec {len(df)} lignes")
        return df
    else:
        logger.warning(f"Fichier {nom_fichier} non trouvé. Génération automatique...")
        return generer_fichier_ventes(nom_fichier)

# ============================================
# 2. VALIDATION DES DONNÉES
# ============================================

def valider_donnees(df):
    """
    Vérifie l'intégrité des données avant calcul
    """
    logger.info("Validation des données...")
    valide = True
    
    # Vérification des colonnes requises
    colonnes_requises = ['ID', 'Prix', 'Quantité', 'Remise']
    for col in colonnes_requises:
        if col not in df.columns:
            logger.error(f"Colonne manquante : {col}")
            valide = False
            return False
    
    # Vérification des valeurs négatives
    if (df['Prix'] < 0).any():
        nb_neg = (df['Prix'] < 0).sum()
        logger.error(f"❌ {nb_neg} prix négatif(s) détecté(s)")
        valide = False
    
    if (df['Quantité'] < 0).any():
        nb_neg = (df['Quantité'] < 0).sum()
        logger.error(f"❌ {nb_neg} quantité(s) négative(s) détectée(s)")
        valide = False
    
    # Vérification des remises (entre 0 et 100%)
    if (df['Remise'] < 0).any() or (df['Remise'] > 100).any():
        nb_inv = ((df['Remise'] < 0) | (df['Remise'] > 100)).sum()
        logger.warning(f"⚠️ {nb_inv} remise(s) invalide(s) détectée(s) - Correction automatique")
        
        # Correction des remises invalides
        df.loc[df['Remise'] < 0, 'Remise'] = 0
        df.loc[df['Remise'] > 100, 'Remise'] = 100
    
    # Vérification des valeurs manquantes
    if df.isnull().any().any():
        logger.warning("⚠️ Des valeurs manquantes détectées - Correction automatique")
        df['Prix'].fillna(df['Prix'].mean(), inplace=True)
        df['Quantité'].fillna(0, inplace=True)
        df['Remise'].fillna(0, inplace=True)
    
    if valide:
        logger.info("✅ Données validées avec succès")
    else:
        logger.error("❌ Validation échouée")
    
    return valide

# ============================================
# 3. ANALYSE DES VENTES
# ============================================

def analyser_ventes(df):
    """
    Effectue tous les calculs d'analyse des ventes
    """
    logger.info("Début de l'analyse des ventes")
    
    # Copie pour ne pas modifier l'original
    df_analyse = df.copy()
    
    print("\n" + "="*60)
    print("🔍 ANALYSE EN COURS...")
    print("="*60)
    
    # 2. Chiffre d'Affaires Brut (Prix × Quantité)
    df_analyse['CA_Brut'] = df_analyse['Prix'] * df_analyse['Quantité']
    logger.debug(f"CA_Brut calculé : {df_analyse['CA_Brut'].sum():.2f} € total")
    
    # 3. CA Net après remise (remise en pourcentage)
    df_analyse['CA_Net'] = df_analyse['CA_Brut'] * (1 - df_analyse['Remise'] / 100)
    logger.debug(f"CA_Net calculé : {df_analyse['CA_Net'].sum():.2f} € total")
    
    # 4. TVA (20% sur le CA Net)
    TVA_TAUX = 0.20
    df_analyse['TVA'] = df_analyse['CA_Net'] * TVA_TAUX
    
    # Affichage détaillé par produit
    print("\n📊 Détail par produit :")
    print("-" * 70)
    print(f"{'ID':<6} {'Prix':<8} {'Qté':<6} {'Remise':<8} {'CA Brut':<12} {'CA Net':<12} {'TVA':<10}")
    print("-" * 70)
    
    for idx, row in df_analyse.iterrows():
        print(f"{row['ID']:<6} {row['Prix']:<8.2f} {row['Quantité']:<6} {row['Remise']:<8.1f}% "
              f"{row['CA_Brut']:<12.2f} {row['CA_Net']:<12.2f} {row['TVA']:<10.2f}")
    
    # 5. CA Total de l'entreprise
    ca_total = df_analyse['CA_Net'].sum()
    ca_brut_total = df_analyse['CA_Brut'].sum()
    tva_total = df_analyse['TVA'].sum()
    remise_totale = ca_brut_total - ca_total
    
    print("\n" + "="*60)
    print("📈 RÉSULTATS GLOBAUX")
    print("="*60)
    print(f"💰 CA Brut total : {ca_brut_total:,.2f} €")
    print(f"🏷️  Remises totales : {remise_totale:,.2f} €")
    print(f"💰 CA Net total : {ca_total:,.2f} €")
    print(f"📊 TVA totale (20%) : {tva_total:,.2f} €")
    
    # 6. ID du produit avec le plus gros bénéfice (CA Net le plus élevé)
    idx_max = df_analyse['CA_Net'].idxmax()
    id_max_benefice = int(df_analyse.loc[idx_max, 'ID'])
    max_benefice = df_analyse.loc[idx_max, 'CA_Net']
    max_remise = df_analyse.loc[idx_max, 'Remise']
    
    print(f"\n🏆 PRODUIT LE PLUS RENTABLE :")
    print(f"   • ID du produit : {id_max_benefice}")
    print(f"   • CA Net généré : {max_benefice:,.2f} €")
    print(f"   • Remise appliquée : {max_remise}%")
    
    # Afficher le top 3 des produits
    print(f"\n📊 TOP 3 DES PRODUITS (par CA Net) :")
    top3 = df_analyse.nlargest(3, 'CA_Net')[['ID', 'CA_Net', 'Remise']]
    for i, (idx, row) in enumerate(top3.iterrows(), 1):
        print(f"   {i}. ID {int(row['ID'])} : {row['CA_Net']:,.2f} € (remise: {row['Remise']}%)")
    
    # 7. Export du fichier final
    df_analyse.to_csv('resultats_final.csv', index=False, encoding='utf-8')
    logger.info("✅ Fichier 'resultats_final.csv' généré")
    print(f"\n💾 Fichier 'resultats_final.csv' sauvegardé")
    
    return df_analyse, ca_total, id_max_benefice, max_benefice

# ============================================
# 4. GRAPHIQUES (BONUS)
# ============================================

def create_graphiques(df_analyse):
    """
    Crée des graphiques pour visualiser les résultats (Bonus)
    """
    try:
        logger.info("Génération des graphiques...")
        
        # Style du graphique
        plt.style.use('seaborn-v0_8-darkgrid')
        
        # Figure avec 2 graphiques côte à côte
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Graphique 1 : Diagramme à barres du CA Net par produit
        produits = df_analyse['ID'].astype(str)
        bars = ax1.bar(produits, df_analyse['CA_Net'], color='steelblue', edgecolor='black')
        ax1.set_xlabel('ID du Produit', fontsize=12)
        ax1.set_ylabel('CA Net (€)', fontsize=12)
        ax1.set_title('Chiffre d\'Affaires Net par Produit', fontsize=14, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Ajouter les valeurs sur les barres
        for bar, val in zip(bars, df_analyse['CA_Net']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                     f'{val:.1f}€', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Colorer la barre du produit le plus rentable
        idx_max = df_analyse['CA_Net'].idxmax()
        bars[idx_max].set_color('gold')
        bars[idx_max].set_edgecolor('darkorange')
        
        # Graphique 2 : Diagramme circulaire (camembert)
        couleurs = plt.cm.viridis(range(len(df_analyse)))
        wedges, texts, autotexts = ax2.pie(df_analyse['CA_Net'], 
                                            labels=produits,
                                            autopct='%1.1f%%',
                                            colors=couleurs,
                                            explode=[0.05] * len(df_analyse),
                                            shadow=True)
        ax2.set_title('Répartition du CA Net par Produit', fontsize=14, fontweight='bold')
        
        # Personnaliser les textes
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
        
        plt.suptitle('📊 Analyse des Ventes', fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        # Sauvegarder le graphique
        plt.savefig('graphiques_ventes.png', dpi=150, bbox_inches='tight')
        plt.show()
        
        logger.info("✅ Graphiques sauvegardés dans 'graphiques_ventes.png'")
        
        # Graphique supplémentaire : Comparaison CA Brut vs CA Net
        fig2, ax = plt.subplots(figsize=(10, 6))
        
        x = np.arange(len(produits))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, df_analyse['CA_Brut'], width, label='CA Brut', 
                       color='lightblue', edgecolor='black')
        bars2 = ax.bar(x + width/2, df_analyse['CA_Net'], width, label='CA Net', 
                       color='darkblue', edgecolor='black')
        
        ax.set_xlabel('ID du Produit', fontsize=12)
        ax.set_ylabel('Montant (€)', fontsize=12)
        ax.set_title('Comparaison CA Brut vs CA Net par Produit', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(produits)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Ajouter les valeurs
        for bar in bars1:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{height:.0f}', ha='center', va='bottom', fontsize=9)
        
        for bar in bars2:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{height:.0f}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('comparaison_ca.png', dpi=150, bbox_inches='tight')
        plt.show()
        
        logger.info("✅ Graphique de comparaison sauvegardé dans 'comparaison_ca.png'")
        
    except Exception as e:
        logger.error(f"Erreur lors de la création des graphiques : {e}")
        print(f"\n⚠️ Impossible de générer les graphiques : {e}")

# ============================================
# 5. LECTURE DYNAMIQUE (BONUS)
# ============================================

def lecture_dynamique_csv(nom_fichier):
    """
    Lit un fichier CSV de manière dynamique (gère différentes tailles)
    """
    try:
        # Vérifier la taille du fichier
        taille_fichier = os.path.getsize(nom_fichier)
        logger.info(f"Taille du fichier : {taille_fichier / 1024:.2f} KB")
        
        # Compter le nombre de lignes
        with open(nom_fichier, 'r', encoding='utf-8') as f:
            nb_lignes = sum(1 for _ in f) - 1  # -1 pour l'en-tête
        
        print(f"\n📊 Informations sur le fichier :")
        print(f"   • Nom : {nom_fichier}")
        print(f"   • Taille : {taille_fichier / 1024:.2f} KB")
        print(f"   • Lignes de données : {nb_lignes}")
        
        # Pour les gros fichiers (>1MB), lecture par lots
        if taille_fichier > 1024 * 1024:  # 1MB
            logger.info("Fichier volumineux détecté - Lecture par lots")
            chunks = []
            for chunk in pd.read_csv(nom_fichier, chunksize=1000):
                chunks.append(chunk)
            df = pd.concat(chunks, ignore_index=True)
            print(f"   • Mode : Lecture par lots (1000 lignes par lot)")
        else:
            df = pd.read_csv(nom_fichier)
            print(f"   • Mode : Lecture standard")
        
        return df
        
    except Exception as e:
        logger.error(f"Erreur lors de la lecture du fichier : {e}")
        return None

# ============================================
# 6. AFFICHAGE DES RÉSULTATS
# ============================================

def afficher_resultats_final(df_analyse):
    """
    Affiche le contenu du fichier de résultats
    """
    print("\n" + "="*80)
    print("📄 APERÇU DU FICHIER 'resultats_final.csv'")
    print("="*80)
    
    # Afficher les 5 premières lignes
    print("\n🔍 Premières lignes :")
    print(df_analyse.head().to_string())
    
    print("\n📋 Structure du fichier final :")
    print(f"   • Nombre de colonnes : {len(df_analyse.columns)}")
    print(f"   • Colonnes : {', '.join(df_analyse.columns)}")
    print(f"   • Nombre de lignes : {len(df_analyse)}")

# ============================================
# 7. FONCTION PRINCIPALE
# ============================================

def main():
    """
    Fonction principale - Point d'entrée du programme
    """
    print("\n" + "="*60)
    print("🚀 PROJET : AUTOMATISATION DES VENTES")
    print(f"📅 Date : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("="*60)
    
    try:
        # Étape 1 : Chargement ou génération du fichier
        print("\n📁 ÉTAPE 1 : CHARGEMENT DES DONNÉES")
        df = charger_fichier_ventes('ventes.csv')
        
        # Étape 2 : Validation
        print("\n🔍 ÉTAPE 2 : VALIDATION DES DONNÉES")
        if not valider_donnees(df):
            logger.error("Validation échouée. Arrêt du programme.")
            return
        
        # Étape 3 : Analyse des ventes
        print("\n📊 ÉTAPE 3 : ANALYSE DES VENTES")
        df_analyse, ca_total, id_max, max_benef = analyser_ventes(df)
        
        # Étape 4 : Graphiques (Bonus)
        print("\n📈 ÉTAPE 4 : GÉNÉRATION DES GRAPHIQUES")
        create_graphiques(df_analyse)
        
        # Étape 5 : Affichage des résultats finaux
        afficher_resultats_final(df_analyse)
        
        # Bilan final
        print("\n" + "="*60)
        print("✅ RAPPORT FINAL")
        print("="*60)
        print(f"✓ Fichier source traité : ventes.csv")
        print(f"✓ Fichier résultats créé : resultats_final.csv")
        print(f"✓ Graphiques sauvegardés : graphiques_ventes.png, comparaison_ca.png")
        print(f"✓ Log d'exécution : analyse_ventes.log")
        
        print("\n🎉 Programme terminé avec succès !")
        
    except FileNotFoundError as e:
        logger.error(f"Fichier non trouvé : {e}")
        print(f"\n❌ Erreur : Le fichier spécifié n'existe pas.")
    except Exception as e:
        logger.error(f"Erreur fatale : {e}")
        print(f"\n❌ Une erreur inattendue s'est produite : {e}")
        raise

# ============================================
# 8. POINT D'ENTRÉE
# ============================================
if __name__ == "__main__":
    main()