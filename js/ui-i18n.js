// Translates the app's interface by replacing English text nodes and placeholders.
// English is written in app.html; add a language by adding a column here.
const T = {
  'Already have old PDF invoices?': ['Sie haben schon PDF-Rechnungen?', 'Vous avez déjà des factures PDF ?'],
  'Convert them with KiteLedger': ['Mit KiteLedger umwandeln', 'Les convertir avec KiteLedger'],
  '(separate paid service: your files are uploaded there, unlike this tool).': ['(separater, kostenpflichtiger Dienst: Dort werden Ihre Dateien hochgeladen, anders als bei diesem Tool).', '(service payant distinct : vos fichiers y sont envoyés, contrairement à cet outil).'],
  'Create invoice': ['Rechnung erstellen', 'Créer une facture'],
  'Batch from CSV': ['Stapel aus CSV', 'Lot depuis CSV'],
  'Open & check an e-invoice': ['E-Rechnung öffnen & prüfen', 'Ouvrir & vérifier une facture'],
  'Pro licence': ['Pro-Lizenz', 'Licence Pro'],
  'How it works': ["So geht's", 'Fonctionnement'],
  Pricing: ['Preise', 'Tarifs'],
  'Free plan': ['Kostenlos', 'Gratuit'],
  Format: ['Format', 'Format'],
  'Output format': ['Ausgabeformat', 'Format de sortie'],
  'PDF language': ['PDF-Sprache', 'Langue du PDF'],
  Currency: ['Währung', 'Devise'],
  'Your business': ['Ihr Unternehmen', 'Votre entreprise'],
  'Company / name': ['Firma / Name', 'Société / nom'],
  Street: ['Straße', 'Rue'],
  Postcode: ['PLZ', 'Code postal'],
  City: ['Ort', 'Ville'],
  'Country (ISO)': ['Land (ISO)', 'Pays (ISO)'],
  'VAT ID': ['USt-IdNr.', 'N° TVA'],
  'Tax number': ['Steuernummer', 'N° fiscal'],
  'Commercial register no.': ['Handelsregister-Nr.', 'N° RCS / SIREN'],
  'Contact name': ['Ansprechpartner', 'Nom du contact'],
  Phone: ['Telefon', 'Téléphone'],
  Email: ['E-Mail', 'E-mail'],
  'E-address scheme': ['Typ der E-Adresse', "Type d'adresse électronique"],
  'E-address / Peppol ID': ['E-Adresse / Peppol-ID', 'Adresse électronique / ID Peppol'],
  'Remember my business details on this device': ['Meine Firmendaten auf diesem Gerät merken', 'Mémoriser mes coordonnées sur cet appareil'],
  Customer: ['Kunde', 'Client'],
  'Saved customers': ['Gespeicherte Kunden', 'Clients enregistrés'],
  'Choose a saved customer…': ['Gespeicherten Kunden wählen…', 'Choisir un client enregistré…'],
  'Save this customer': ['Kunde speichern', 'Enregistrer ce client'],
  Delete: ['Löschen', 'Supprimer'],
  'Contact person': ['Ansprechpartner', 'Contact'],
  Invoice: ['Rechnung', 'Facture'],
  'Document type': ['Dokumenttyp', 'Type de document'],
  'Credit note / correction': ['Rechnungskorrektur', 'Avoir'],
  'Invoice number': ['Rechnungsnummer', 'N° de facture'],
  'Issue date': ['Rechnungsdatum', "Date d'émission"],
  'Delivery / service date': ['Leistungsdatum', 'Date de livraison / prestation'],
  'Due date': ['Fälligkeitsdatum', "Date d'échéance"],
  'Buyer reference / Leitweg-ID': ['Käuferreferenz / Leitweg-ID', 'Référence acheteur'],
  'Order number': ['Bestellnummer', 'N° de commande'],
  'Corrects invoice no.': ['Korrigiert Rechnung Nr.', 'Corrige la facture n°'],
  'Date of that invoice': ['Datum dieser Rechnung', 'Date de cette facture'],
  Note: ['Hinweis', 'Note'],
  Items: ['Positionen', 'Lignes'],
  Item: ['Leistung', 'Désignation'],
  Qty: ['Menge', 'Qté'],
  Unit: ['Einheit', 'Unité'],
  'Unit price': ['Einzelpreis', 'Prix unitaire'],
  VAT: ['USt.', 'TVA'],
  'Rate %': ['Satz %', 'Taux %'],
  Net: ['Netto', 'HT'],
  '+ Add item': ['+ Position hinzufügen', '+ Ajouter une ligne'],
  'VAT exemption reason (required for exempt / reverse charge)': ['Grund der Steuerbefreiung (Pflicht bei Befreiung / Reverse Charge)', "Motif d'exonération (obligatoire si exonéré / autoliquidation)"],
  Payment: ['Zahlung', 'Paiement'],
  Method: ['Zahlungsart', 'Moyen'],
  'SEPA credit transfer': ['SEPA-Überweisung', 'Virement SEPA'],
  'SEPA direct debit': ['SEPA-Lastschrift', 'Prélèvement SEPA'],
  'Card payment': ['Kartenzahlung', 'Carte bancaire'],
  Cash: ['Bar', 'Espèces'],
  Other: ['Sonstige', 'Autre'],
  'Account holder': ['Kontoinhaber', 'Titulaire du compte'],
  'Payment reference': ['Verwendungszweck', 'Référence de paiement'],
  'Payment terms': ['Zahlungsbedingungen', 'Conditions de paiement'],
  Totals: ['Summen', 'Totaux'],
  Total: ['Gesamt', 'Total TTC'],
  Checks: ['Prüfung', 'Contrôles'],
  'Download XML only': ['Nur XML herunterladen', 'Télécharger le XML seul'],
  'Fill with sample data': ['Mit Beispieldaten füllen', "Remplir avec un exemple"],
  'Clear form': ['Formular leeren', 'Vider le formulaire'],
  'Everything runs in your browser. No invoice data leaves this device.': ['Alles läuft in Ihrem Browser. Keine Rechnungsdaten verlassen dieses Gerät.', 'Tout fonctionne dans votre navigateur. Aucune donnée ne quitte cet appareil.'],
  'Drop an e-invoice here': ['E-Rechnung hier ablegen', 'Déposez une facture ici'],
  'or click to choose': ['oder klicken zum Auswählen', 'ou cliquez pour choisir'],
  'Create many invoices from a spreadsheet': ['Viele Rechnungen aus einer Tabelle erstellen', 'Créer de nombreuses factures depuis un tableur'],
  'Download CSV template': ['CSV-Vorlage herunterladen', 'Télécharger le modèle CSV'],
  'Drop your CSV here': ['CSV hier ablegen', 'Déposez votre CSV ici'],
  'Licence key': ['Lizenzschlüssel', 'Clé de licence'],
  Activate: ['Aktivieren', 'Activer'],
  'Get Pro': ['Pro holen', 'Passer à Pro'],
  'Ready. All pre-flight checks passed.': ['Bereit. Alle Prüfungen bestanden.', 'Prêt. Tous les contrôles sont passés.'],
};
const PH = {
  'if no VAT ID': ['falls keine USt-IdNr.', 'si pas de n° TVA'],
  'Item or service': ['Leistung oder Artikel', 'Produit ou service'],
  'Description (optional)': ['Beschreibung (optional)', 'Description (facultatif)'],
  'defaults to invoice no.': ['Standard: Rechnungsnummer', 'par défaut : n° de facture'],
  'Payable within 14 days without deduction.': ['Zahlbar innerhalb 14 Tagen ohne Abzug.', 'Payable sous 14 jours sans escompte.'],
};
const IDX = { de: 0, fr: 1 };

export function uiLang() {
  const q = new URLSearchParams(location.search).get('lang');
  if (q && (q in IDX || q === 'en')) {
    try { localStorage.setItem('einv.uilang', q); } catch {}
    return q;
  }
  try {
    const s = localStorage.getItem('einv.uilang');
    if (s) return s;
  } catch {}
  const n = (navigator.language || 'en').slice(0, 2);
  return n in IDX ? n : 'en';
}

export function translateUI(root = document.body, lang = uiLang()) {
  document.documentElement.lang = lang;
  if (!(lang in IDX)) return;
  const i = IDX[lang];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const n of nodes) {
    const key = n.nodeValue.trim();
    if (key && T[key]) n.nodeValue = n.nodeValue.replace(key, T[key][i]);
  }
  for (const el of root.querySelectorAll('[placeholder]')) {
    const p = PH[el.getAttribute('placeholder')];
    if (p) el.setAttribute('placeholder', p[i]);
  }
}

export function t(text, lang = uiLang()) {
  return lang in IDX && T[text] ? T[text][IDX[lang]] : text;
}
