import React, { useState, useEffect } from 'react';
import { create } from 'zustand';

// API configuration for FastAPI backend
const API_BASE_URL = 'http://localhost:8000/api/v1';

// TypeScript interfaces
interface Contact {
  id?: number;
  name: string;
  linkedinUrl: string;
}

interface Application {
  id: number;
  companyName: string;
  dateApplied: string;
  status: string;
  createdAt?: string;
  updatedAt?: string;
  contacts: Contact[];
}

interface ApplicationCreate {
  companyName: string;
  dateApplied: string;
  status: string;
  contacts: Contact[];
}

interface ApplicationStore {
  applications: Application[];
  isLoading: boolean;
  error: string | null;
  fetchApplications: () => Promise<void>;
  addApplication: (application: ApplicationCreate) => Promise<Application>;
  updateApplication: (id: number, updates: ApplicationCreate) => Promise<Application>;
  deleteApplication: (id: number) => Promise<void>;
}

// API service functions
const api = {
  async getApplications(): Promise<Application[]> {
    const response = await fetch(`${API_BASE_URL}/applications`);
    if (!response.ok) throw new Error('Failed to fetch applications');
    return response.json();
  },

  async createApplication(application: ApplicationCreate): Promise<Application> {
    const response = await fetch(`${API_BASE_URL}/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        company_name: application.companyName,
        date_applied: application.dateApplied,
        status: application.status,
        contacts: application.contacts.map(c => ({
          name: c.name,
          linkedin_url: c.linkedinUrl
        }))
      }),
    });
    if (!response.ok) throw new Error('Failed to create application');
    return response.json();
  },

  async updateApplication(id: number, application: ApplicationCreate): Promise<Application> {
    const response = await fetch(`${API_BASE_URL}/applications/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        company_name: application.companyName,
        date_applied: application.dateApplied,
        status: application.status,
        contacts: application.contacts.map(c => ({
          name: c.name,
          linkedin_url: c.linkedinUrl
        }))
      }),
    });
    if (!response.ok) throw new Error('Failed to update application');
    return response.json();
  },

  async deleteApplication(id: number): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE_URL}/applications/${id}`, {
      method: 'DELETE',
    });
    if (!response.ok) throw new Error('Failed to delete application');
    return response.json();
  },
};

// Helper function to convert snake_case from API to camelCase for frontend
const convertToCamelCase = (app: any): Application => ({
  id: app.id,
  companyName: app.company_name,
  dateApplied: app.date_applied,
  status: app.status,
  createdAt: app.created_at,
  updatedAt: app.updated_at,
  contacts: app.contacts.map((c: any) => ({
    id: c.id,
    name: c.name,
    linkedinUrl: c.linkedin_url
  }))
});

// Zustand store with API integration
const useApplicationStore = create<ApplicationStore>((set) => ({
  applications: [],
  isLoading: false,
  error: null,

  fetchApplications: async () => {
    set({ isLoading: true, error: null });
    try {
      const applications = await api.getApplications();
      const convertedApps = applications.map(convertToCamelCase);
      set({ applications: convertedApps, isLoading: false });
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false });
      console.error('Error fetching applications:', error);
    }
  },

  addApplication: async (application: ApplicationCreate) => {
    set({ isLoading: true, error: null });
    try {
      const newApplication = await api.createApplication(application);
      const convertedApp = convertToCamelCase(newApplication);
      set((state) => ({
        applications: [...state.applications, convertedApp],
        isLoading: false,
      }));
      return convertedApp;
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false });
      console.error('Error adding application:', error);
      throw error;
    }
  },

  updateApplication: async (id: number, updates: ApplicationCreate) => {
    set({ isLoading: true, error: null });
    try {
      const updatedApplication = await api.updateApplication(id, updates);
      const convertedApp = convertToCamelCase(updatedApplication);
      set((state) => ({
        applications: state.applications.map((app) =>
          app.id === id ? convertedApp : app
        ),
        isLoading: false,
      }));
      return convertedApp;
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false });
      console.error('Error updating application:', error);
      throw error;
    }
  },

  deleteApplication: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      await api.deleteApplication(id);
      set((state) => ({
        applications: state.applications.filter((app) => app.id !== id),
        isLoading: false,
      }));
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false });
      console.error('Error deleting application:', error);
      throw error;
    }
  },
}));

// Status badge component
const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const statusStyles: Record<string, string> = {
    'In Progress': 'bg-blue-100 text-blue-800 border-blue-300',
    'Interview Step 1': 'bg-purple-100 text-purple-800 border-purple-300',
    'Interview Step 2': 'bg-purple-100 text-purple-800 border-purple-300',
    'Interview Step 3': 'bg-purple-100 text-purple-800 border-purple-300',
    'Interview Step 4': 'bg-purple-100 text-purple-800 border-purple-300',
    'Ghosted': 'bg-gray-100 text-gray-800 border-gray-300',
    'Rejected': 'bg-red-100 text-red-800 border-red-300',
    'Offer': 'bg-green-100 text-green-800 border-green-300',
  };

  return (
    <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${statusStyles[status] || 'bg-gray-100 text-gray-800'}`}>
      {status}
    </span>
  );
};

// Contact chip component with LinkedIn hover
const ContactChip: React.FC<{ name: string; linkedinUrl: string }> = ({ name, linkedinUrl }) => {
  return (
    <a
      href={linkedinUrl}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800 hover:bg-indigo-200 transition-colors duration-200 cursor-pointer mr-2 mb-2"
      title={`View ${name}'s LinkedIn profile`}
    >
      {name}
      <svg className="w-3 h-3 ml-1" fill="currentColor" viewBox="0 0 20 20">
        <path d="M11 3a1 1 0 100 2h2.586l-6.293 6.293a1 1 0 101.414 1.414L15 6.414V9a1 1 0 102 0V4a1 1 0 00-1-1h-5z" />
        <path d="M5 5a2 2 0 00-2 2v8a2 2 0 002 2h8a2 2 0 002-2v-3a1 1 0 10-2 0v3H5V7h3a1 1 0 000-2H5z" />
      </svg>
    </a>
  );
};

// Loading spinner component
const LoadingSpinner: React.FC = () => (
  <div className="flex justify-center items-center py-12">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
  </div>
);

// Application form component
const ApplicationForm: React.FC<{ onClose: () => void; editingApp: Application | null }> = ({ 
  onClose, 
  editingApp 
}) => {
  const { addApplication, updateApplication } = useApplicationStore();
  const [formData, setFormData] = useState<ApplicationCreate>(
    editingApp || {
      companyName: '',
      dateApplied: new Date().toISOString().split('T')[0],
      status: 'In Progress',
      contacts: [],
    }
  );
  const [contactName, setContactName] = useState('');
  const [contactLinkedIn, setContactLinkedIn] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const statusOptions = [
    'In Progress',
    'Interview Step 1',
    'Interview Step 2',
    'Interview Step 3',
    'Interview Step 4',
    'Ghosted',
    'Rejected',
    'Offer',
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      if (editingApp) {
        await updateApplication(editingApp.id, formData);
      } else {
        await addApplication(formData);
      }
      onClose();
    } catch (error) {
      alert('Failed to save application. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const addContact = () => {
    if (contactName.trim()) {
      setFormData({
        ...formData,
        contacts: [
          ...formData.contacts,
          { name: contactName, linkedinUrl: contactLinkedIn },
        ],
      });
      setContactName('');
      setContactLinkedIn('');
    }
  };

  const removeContact = (index: number) => {
    setFormData({
      ...formData,
      contacts: formData.contacts.filter((_, i) => i !== index),
    });
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-800">
              {editingApp ? 'Edit Application' : 'Add New Application'}
            </h2>
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 text-2xl"
              disabled={isSubmitting}
            >
              ×
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Company Name *
              </label>
              <input
                type="text"
                required
                value={formData.companyName}
                onChange={(e) =>
                  setFormData({ ...formData, companyName: e.target.value })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="e.g., Google, Microsoft..."
                disabled={isSubmitting}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Date Applied *
              </label>
              <input
                type="date"
                required
                value={formData.dateApplied}
                onChange={(e) =>
                  setFormData({ ...formData, dateApplied: e.target.value })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                disabled={isSubmitting}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Status *
              </label>
              <select
                value={formData.status}
                onChange={(e) =>
                  setFormData({ ...formData, status: e.target.value })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                disabled={isSubmitting}
              >
                {statusOptions.map((status) => (
                  <option key={status} value={status}>
                    {status}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Contacts
              </label>
              <div className="space-y-2 mb-3">
                {formData.contacts.map((contact, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between bg-gray-50 p-2 rounded"
                  >
                    <ContactChip
                      name={contact.name}
                      linkedinUrl={contact.linkedinUrl}
                    />
                    <button
                      type="button"
                      onClick={() => removeContact(index)}
                      className="text-red-500 hover:text-red-700"
                      disabled={isSubmitting}
                    >
                      Remove
                    </button>
                  </div>
                ))}
              </div>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={contactName}
                  onChange={(e) => setContactName(e.target.value)}
                  placeholder="Contact name"
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isSubmitting}
                />
                <input
                  type="url"
                  value={contactLinkedIn}
                  onChange={(e) => setContactLinkedIn(e.target.value)}
                  placeholder="LinkedIn URL"
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isSubmitting}
                />
                <button
                  type="button"
                  onClick={addContact}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 whitespace-nowrap disabled:opacity-50 disabled:cursor-not-allowed"
                  disabled={isSubmitting}
                >
                  Add
                </button>
              </div>
            </div>

            <div className="flex justify-end gap-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={isSubmitting}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={isSubmitting}
              >
                {isSubmitting
                  ? 'Saving...'
                  : editingApp
                  ? 'Update Application'
                  : 'Add Application'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

// Main dashboard component
const JobTrackerDashboard: React.FC = () => {
  const { applications, isLoading, error, fetchApplications, deleteApplication } =
    useApplicationStore();
  const [showForm, setShowForm] = useState(false);
  const [editingApp, setEditingApp] = useState<Application | null>(null);
  const [filterStatus, setFilterStatus] = useState('All');
  const [sortBy, setSortBy] = useState('dateDesc');

  // Fetch applications on component mount
  useEffect(() => {
    fetchApplications();
  }, [fetchApplications]);

  const statusOptions = [
    'All',
    'In Progress',
    'Interview Step 1',
    'Interview Step 2',
    'Interview Step 3',
    'Interview Step 4',
    'Ghosted',
    'Rejected',
    'Offer',
  ];

  const filteredApplications = applications.filter(
    (app) => filterStatus === 'All' || app.status === filterStatus
  );

  const sortedApplications = [...filteredApplications].sort((a, b) => {
    if (sortBy === 'dateDesc') return new Date(b.dateApplied).getTime() - new Date(a.dateApplied).getTime();
    if (sortBy === 'dateAsc') return new Date(a.dateApplied).getTime() - new Date(b.dateApplied).getTime();
    if (sortBy === 'company') return a.companyName.localeCompare(b.companyName);
    return 0;
  });

  const handleEdit = (app: Application) => {
    setEditingApp(app);
    setShowForm(true);
  };

  const handleCloseForm = () => {
    setShowForm(false);
    setEditingApp(null);
  };

  const handleDelete = async (app: Application) => {
    if (
      window.confirm(
        `Are you sure you want to delete the application to ${app.companyName}?`
      )
    ) {
      try {
        await deleteApplication(app.id);
      } catch (error) {
        alert('Failed to delete application. Please try again.');
      }
    }
  };

  const getStatusCount = (status: string) => {
    return applications.filter((app) => app.status === status).length;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  if (isLoading && applications.length === 0) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Job Application Tracker
          </h1>
          <p className="text-gray-600">
            Track and manage your job applications in one place
          </p>
        </div>

        {/* Error message */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Total Applications</div>
            <div className="text-3xl font-bold text-gray-800">{applications.length}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">In Progress</div>
            <div className="text-3xl font-bold text-blue-600">
              {getStatusCount('In Progress')}
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Interviews</div>
            <div className="text-3xl font-bold text-purple-600">
              {['Interview Step 1', 'Interview Step 2', 'Interview Step 3', 'Interview Step 4'].reduce(
                (sum, status) => sum + getStatusCount(status),
                0
              )}
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Offers</div>
            <div className="text-3xl font-bold text-green-600">
              {getStatusCount('Offer')}
            </div>
          </div>
        </div>

        {/* Filters and Actions */}
        <div className="bg-white rounded-lg shadow p-4 mb-6">
          <div className="flex flex-wrap gap-4 items-center justify-between">
            <div className="flex flex-wrap gap-3 items-center">
              <div>
                <label className="text-sm text-gray-600 mr-2">Filter:</label>
                <select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {statusOptions.map((status) => (
                    <option key={status} value={status}>
                      {status}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-gray-600 mr-2">Sort by:</label>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="dateDesc">Newest First</option>
                  <option value="dateAsc">Oldest First</option>
                  <option value="company">Company Name</option>
                </select>
              </div>
            </div>
            <button
              onClick={() => setShowForm(true)}
              className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 shadow-md hover:shadow-lg transition-all duration-200 flex items-center gap-2"
            >
              <span className="text-xl">+</span>
              Add Application
            </button>
          </div>
        </div>

        {/* Applications Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          {sortedApplications.length === 0 ? (
            <div className="p-12 text-center">
              <div className="text-gray-400 mb-4">
                <svg
                  className="mx-auto h-12 w-12"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                No applications yet
              </h3>
              <p className="text-gray-500 mb-4">
                Start tracking your job applications by adding your first one
              </p>
              <button
                onClick={() => setShowForm(true)}
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                Add Your First Application
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Company
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Date Applied
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Contacts
                    </th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {sortedApplications.map((app) => (
                    <tr key={app.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium text-gray-900">
                          {app.companyName}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm text-gray-500">
                          {formatDate(app.dateApplied)}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <StatusBadge status={app.status} />
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex flex-wrap">
                          {app.contacts.length > 0 ? (
                            app.contacts.map((contact, index) => (
                              <ContactChip
                                key={index}
                                name={contact.name}
                                linkedinUrl={contact.linkedinUrl}
                              />
                            ))
                          ) : (
                            <span className="text-sm text-gray-400">No contacts</span>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button
                          onClick={() => handleEdit(app)}
                          className="text-indigo-600 hover:text-indigo-900 mr-4"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => handleDelete(app)}
                          className="text-red-600 hover:text-red-900"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Form Modal */}
      {showForm && (
        <ApplicationForm onClose={handleCloseForm} editingApp={editingApp} />
      )}
    </div>
  );
};

export default JobTrackerDashboard;
