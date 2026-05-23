const translations = {
  en: {
    appName: 'MAP GO — National GO Registry',
    subtitle: 'Guarantees of Origin — National Registry',
    home: 'Home',
    reports: 'Reports',
    plants: 'Plants',
    market: 'Market',
    users: 'Users',
    approvals: 'Approvals',
    certificates: 'Certificates',
    audit: 'Registry Audit',
    dashboard: 'Dashboard',
    accounts: 'Accounts',
    devices: 'Devices',
    transfers: 'Transfers',
    landingCTA: 'Get started',
    register: 'Register',
    kyc: 'KYC / Registration',
    login: 'Log In',
    auth_title: 'MAP GO Access',
    auth_subtitle: 'European Energy Certificate System (EECS)',
    email_label: 'EECS Email / Registry ID',
    pass_label: 'Access Passphrase',
    btn_auth: 'Authenticate to Registry',
  },
  fr: {
    appName: 'MAP GO — Registre national des GO',
    subtitle: "Certificats d'Origine — Registre national",
    home: 'Accueil',
    reports: 'Rapports',
    plants: 'Installations',
    market: 'Marché',
    users: 'Utilisateurs',
    approvals: 'Approbations',
    certificates: 'Certificats',
    audit: 'Audit du Registre',
    dashboard: 'Tableau de bord',
    accounts: 'Comptes',
    devices: 'Installations',
    transfers: 'Transferts',
    landingCTA: 'Commencer',
    register: 'S\u2019inscrire',
    kyc: 'KYC / Enregistrement',
    login: 'Connexion',
    auth_title: 'Accès MAP GO',
    auth_subtitle: 'Système Européen de Certificats Energétiques (EECS)',
    email_label: 'Email EECS / ID Registre',
    pass_label: 'Mot de passe',
    btn_auth: 'Authentification au Registre',
  }
};

export function getLang() {
  if (typeof window !== 'undefined') {
    return localStorage.getItem('lang') || 'en';
  }
  return 'en';
}

export function setLang(lang) {
  if (typeof window !== 'undefined') {
    localStorage.setItem('lang', lang.toLowerCase());
  }
}

export function t(key) {
  const lang = getLang();
  return (translations[lang] && translations[lang][key]) || translations['en'][key] || key;
}

const i18n = { t, getLang, setLang };
export default i18n;
