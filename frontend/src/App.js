import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Configure axios with timeout
axios.defaults.timeout = 15000; // 15 seconds timeout

// Component per creare/modificare abbonamento
const AbbonamentoForm = ({ abbonamento, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    nome: '',
    prezzo: '',
    data_prossimo_rinnovo: '',
    tipo_rinnovo: 'mensile',
    giorni_personalizzati: '',
    si_rinnova: true,
    categoria: 'streaming',
    descrizione: '',
    metodo_pagamento: 'carta_credito',
    ...abbonamento
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    const payload = {
      ...formData,
      prezzo: parseFloat(formData.prezzo),
      giorni_personalizzati: formData.giorni_personalizzati ? parseInt(formData.giorni_personalizzati) : null
    };

    try {
      if (abbonamento) {
        // Update existing
        await axios.put(`${API}/abbonamenti/${abbonamento.id}`, payload);
      } else {
        // Create new
        await axios.post(`${API}/abbonamenti`, payload);
      }
      onSave();
    } catch (error) {
      console.error('Errore nel salvare abbonamento:', error);
      alert('Errore nel salvare abbonamento');
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md max-h-[90vh] overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">
          {abbonamento ? 'Modifica Abbonamento' : 'Nuovo Abbonamento'}
        </h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Nome</label>
            <input
              type="text"
              required
              value={formData.nome}
              onChange={(e) => setFormData({...formData, nome: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="es. Netflix"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Prezzo (€)</label>
            <input
              type="number"
              step="0.01"
              required
              value={formData.prezzo}
              onChange={(e) => setFormData({...formData, prezzo: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="9.99"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Prossimo Rinnovo</label>
            <input
              type="date"
              required
              value={formData.data_prossimo_rinnovo}
              onChange={(e) => setFormData({...formData, data_prossimo_rinnovo: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Tipo Rinnovo</label>
            <select
              value={formData.tipo_rinnovo}
              onChange={(e) => setFormData({...formData, tipo_rinnovo: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="settimanale">Settimanale</option>
              <option value="mensile">Mensile</option>
              <option value="trimestrale">Trimestrale</option>
              <option value="semestrale">Semestrale</option>
              <option value="annuale">Annuale</option>
              <option value="personalizzato">Personalizzato</option>
            </select>
          </div>

          {formData.tipo_rinnovo === 'personalizzato' && (
            <div>
              <label className="block text-sm font-medium mb-1">Giorni Personalizzati</label>
              <input
                type="number"
                required
                value={formData.giorni_personalizzati}
                onChange={(e) => setFormData({...formData, giorni_personalizzati: e.target.value})}
                className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="30"
              />
            </div>
          )}

          <div>
            <label className="block text-sm font-medium mb-1">Categoria</label>
            <select
              value={formData.categoria}
              onChange={(e) => setFormData({...formData, categoria: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="streaming">Streaming</option>
              <option value="software">Software</option>
              <option value="gaming">Gaming</option>
              <option value="fitness">Fitness</option>
              <option value="musica">Musica</option>
              <option value="news">News</option>
              <option value="cloud">Cloud</option>
              <option value="altro">Altro</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Metodo Pagamento</label>
            <select
              value={formData.metodo_pagamento}
              onChange={(e) => setFormData({...formData, metodo_pagamento: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="carta_credito">Carta di Credito</option>
              <option value="carta_debito">Carta di Debito</option>
              <option value="paypal">PayPal</option>
              <option value="bonifico">Bonifico</option>
              <option value="altro">Altro</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Descrizione</label>
            <textarea
              value={formData.descrizione}
              onChange={(e) => setFormData({...formData, descrizione: e.target.value})}
              className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows="2"
              placeholder="Dettagli aggiuntivi..."
            />
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              checked={formData.si_rinnova}
              onChange={(e) => setFormData({...formData, si_rinnova: e.target.checked})}
              className="mr-2"
            />
            <label className="text-sm">Si rinnova automaticamente</label>
          </div>

          <div className="flex space-x-2 pt-4">
            <button
              type="submit"
              className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors"
            >
              Salva
            </button>
            <button
              type="button"
              onClick={onCancel}
              className="flex-1 bg-gray-300 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-400 transition-colors"
            >
              Annulla
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Component per la card dell'abbonamento
const AbbonamentoCard = ({ abbonamento, onEdit, onDelete, isDeleting }) => {
  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('it-IT');
  };

  const getGiorniMancanti = (dateStr) => {
    const today = new Date();
    const targetDate = new Date(dateStr);
    const diffTime = targetDate - today;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const giorni = getGiorniMancanti(abbonamento.data_prossimo_rinnovo);
  const isScadenzaVicina = giorni <= 3;
  const isScaduto = giorni < 0;

  return (
    <div className={`bg-white rounded-lg shadow-md p-4 border-l-4 ${
      isScaduto ? 'border-red-500' : isScadenzaVicina ? 'border-orange-500' : 'border-green-500'
    }`}>
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-semibold text-lg">{abbonamento.nome}</h3>
        <div className="flex space-x-1">
          <button
            onClick={() => onEdit(abbonamento)}
            className="text-blue-600 hover:text-blue-800 p-1"
            title="Modifica"
          >
            ✏️
          </button>
          <button
            onClick={() => onDelete(abbonamento.id)}
            disabled={isDeleting}
            className={`p-1 ${isDeleting ? 'text-gray-400 cursor-not-allowed' : 'text-red-600 hover:text-red-800'}`}
            title={isDeleting ? "Eliminazione in corso..." : "Elimina"}
          >
            {isDeleting ? '⏳' : '🗑️'}
          </button>
        </div>
      </div>
      
      <div className="space-y-1 text-sm text-gray-600">
        <p><strong>Prezzo:</strong> €{abbonamento.prezzo}</p>
        <p><strong>Rinnovo:</strong> {formatDate(abbonamento.data_prossimo_rinnovo)}</p>
        <p><strong>Tipo:</strong> {abbonamento.tipo_rinnovo}</p>
        <p><strong>Categoria:</strong> {abbonamento.categoria}</p>
        <p><strong>Pagamento:</strong> {abbonamento.metodo_pagamento.replace('_', ' ')}</p>
        {abbonamento.descrizione && (
          <p><strong>Note:</strong> {abbonamento.descrizione}</p>
        )}
      </div>

      <div className={`mt-3 text-sm font-medium ${
        isScaduto ? 'text-red-600' : isScadenzaVicina ? 'text-orange-600' : 'text-green-600'
      }`}>
        {isScaduto ? 
          `Scaduto ${Math.abs(giorni)} giorni fa` : 
          giorni === 0 ? 
          'Scade oggi!' : 
          `${giorni} giorni al ${abbonamento.si_rinnova ? 'rinnovo' : 'termine'}`
        }
      </div>
      
      {!abbonamento.si_rinnova && (
        <div className="mt-2 text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded">
          Non si rinnova automaticamente
        </div>
      )}
    </div>
  );
};

// Component principale
function App() {
  const [abbonamenti, setAbbonamenti] = useState([]);
  const [statistiche, setStatistiche] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingAbbonamento, setEditingAbbonamento] = useState(null);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(null); // Track which subscription is being deleted

  const fetchAbbonamenti = async () => {
    try {
      const response = await axios.get(`${API}/abbonamenti`);
      setAbbonamenti(response.data);
    } catch (error) {
      console.error('Errore nel caricare abbonamenti:', error);
    }
  };

  const fetchStatistiche = async () => {
    try {
      const response = await axios.get(`${API}/statistiche`);
      setStatistiche(response.data);
    } catch (error) {
      console.error('Errore nel caricare statistiche:', error);
    }
  };

  const handleSave = () => {
    setShowForm(false);
    setEditingAbbonamento(null);
    fetchAbbonamenti();
    fetchStatistiche();
  };

  const handleEdit = (abbonamento) => {
    setEditingAbbonamento(abbonamento);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (deleting) return; // Prevent multiple delete operations
    
    const confirmed = window.confirm('Sei sicuro di voler eliminare questo abbonamento?');
    if (!confirmed) return;
    
    setDeleting(id);
    
    try {
      console.log('Deleting subscription with ID:', id);
      
      // Make the delete request with timeout
      const response = await Promise.race([
        axios.delete(`${API}/abbonamenti/${id}`),
        new Promise((_, reject) => 
          setTimeout(() => reject(new Error('Timeout')), 10000)
        )
      ]);
      
      console.log('Delete successful:', response.data);
      
      // Immediately update UI by filtering out deleted item
      setAbbonamenti(prev => prev.filter(abb => abb.id !== id));
      
      // Refresh statistics
      fetchStatistiche();
      
      console.log('UI updated after delete');
      
    } catch (error) {
      console.error('Error deleting subscription:', error);
      
      // If it's a timeout error, still try to refresh to see if delete succeeded
      if (error.message === 'Timeout') {
        console.log('Timeout occurred, refreshing data to check result...');
        fetchAbbonamenti();
        fetchStatistiche();
      } else {
        alert('Errore nell\'eliminare abbonamento: ' + (error.response?.data?.detail || error.message));
      }
    } finally {
      setTimeout(() => setDeleting(null), 500); // Clear deleting state after short delay
    }
  };

  useEffect(() => {
    const loadData = async () => {
      await Promise.all([fetchAbbonamenti(), fetchStatistiche()]);
      setLoading(false);
    };
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Caricamento...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <h1 className="text-2xl font-bold text-gray-900">
              💳 I Miei Abbonamenti
            </h1>
            <button
              onClick={() => setShowForm(true)}
              className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
            >
              + Nuovo Abbonamento
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Statistiche */}
        {statistiche && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-white p-4 rounded-lg shadow">
              <div className="text-sm text-gray-500">Totale Abbonamenti</div>
              <div className="text-2xl font-bold text-blue-600">{statistiche.totale_abbonamenti}</div>
            </div>
            <div className="bg-white p-4 rounded-lg shadow">
              <div className="text-sm text-gray-500">Spesa Mensile</div>
              <div className="text-2xl font-bold text-green-600">€{statistiche.spesa_mensile_totale}</div>
            </div>
            <div className="bg-white p-4 rounded-lg shadow">
              <div className="text-sm text-gray-500">Spesa Annuale</div>
              <div className="text-2xl font-bold text-purple-600">€{statistiche.spesa_annuale_totale}</div>
            </div>
            <div className="bg-white p-4 rounded-lg shadow">
              <div className="text-sm text-gray-500">Rinnovi Prossimi (7gg)</div>
              <div className="text-2xl font-bold text-orange-600">{statistiche.prossimi_rinnovi_7_giorni}</div>
            </div>
          </div>
        )}

        {/* Lista Abbonamenti */}
        {abbonamenti.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-gray-400 text-6xl mb-4">📱</div>
            <h2 className="text-xl text-gray-600 mb-2">Nessun abbonamento ancora</h2>
            <p className="text-gray-500 mb-4">Inizia aggiungendo il tuo primo abbonamento</p>
            <button
              onClick={() => setShowForm(true)}
              className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 transition-colors"
            >
              Aggiungi Abbonamento
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {abbonamenti
              .sort((a, b) => new Date(a.data_prossimo_rinnovo) - new Date(b.data_prossimo_rinnovo))
              .map((abbonamento) => (
                <AbbonamentoCard
                  key={abbonamento.id}
                  abbonamento={abbonamento}
                  onEdit={handleEdit}
                  onDelete={handleDelete}
                  isDeleting={deleting === abbonamento.id}
                />
              ))}
          </div>
        )}
      </div>

      {/* Form Modal */}
      {showForm && (
        <AbbonamentoForm
          abbonamento={editingAbbonamento}
          onSave={handleSave}
          onCancel={() => {
            setShowForm(false);
            setEditingAbbonamento(null);
          }}
        />
      )}
    </div>
  );
}

export default App;