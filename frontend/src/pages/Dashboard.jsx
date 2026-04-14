import React, { useState } from 'react'
import { useAuth } from '../features/auth/AuthContext'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../services/api'

const Dashboard = () => {
  const { user, logout } = useAuth()
  const queryClient = useQueryClient()
  const [activeView, setActiveView] = useState('home') // 'home' or 'schedule'
  const [selectedDoctor, setSelectedDoctor] = useState(null)
  
  // DR Form for Availability
  const [slotData, setSlotData] = useState({ date: '', start_time: '', end_time: '' })
  
  // Handle OAuth Redirect Status
  React.useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const status = params.get('google')
    if (status === 'connected') {
      alert('Google Calendar linked successfully! ✅')
      // Clear params to avoid repeat alerts
      window.history.replaceState({}, document.title, window.location.pathname)
    } else if (status === 'error') {
      alert('Failed to link Google Calendar. Please try again. ❌')
      window.history.replaceState({}, document.title, window.location.pathname)
    }
  }, [])

  // --- QUERIES ---
  
  // (Patient) Fetch all doctors
  const { data: doctorsData } = useQuery({
    queryKey: ['doctors'],
    queryFn: () => api.get('/doctors/').then(res => res.data.data),
    enabled: user?.role === 'PATIENT'
  })

  // (Patient) Fetch availability for selected doctor
  const { data: availabilityData } = useQuery({
    queryKey: ['availability', selectedDoctor],
    queryFn: () => api.get(`/availability/?doctor_id=${selectedDoctor}`).then(res => res.data.data),
    enabled: !!selectedDoctor
  })

  // (Doctor) Fetch their own upcoming appointments (Bookings)
  const { data: doctorAppointments } = useQuery({
    queryKey: ['doctorDashboard'],
    queryFn: () => api.get('/doctors/dashboard/').then(res => res.data.data),
    enabled: user?.role === 'DOCTOR'
  })

  // (Doctor) Fetch their own active availability slots
  const { data: mySlots } = useQuery({
    queryKey: ['myAvailability', user?.doctor_profile_id],
    queryFn: () => api.get(`/availability/?doctor_id=${user.doctor_profile_id}`).then(res => res.data.data),
    enabled: user?.role === 'DOCTOR' && !!user?.doctor_profile_id
  })

  // (Patient) Fetch their own appointments
  const { data: patientAppointments } = useQuery({
    queryKey: ['patientDashboard'],
    queryFn: () => api.get('/patients/dashboard/').then(res => res.data.data),
    enabled: user?.role === 'PATIENT'
  })

  // --- MUTATIONS ---

  // (Patient) Book a slot
  const bookingMutation = useMutation({
    mutationFn: (availId) => api.post('/bookings/', 
      { doctor: selectedDoctor, patient: user.id, availability: availId },
      { headers: { 'X-Idempotency-Key': crypto.randomUUID() } }
    ),
    onSuccess: () => {
      alert('Booking confirmed!')
      queryClient.invalidateQueries(['availability'])
      queryClient.invalidateQueries(['doctorDashboard'])
    },
    onError: (err) => {
      // Show the specific error message from our improved backend response
      const msg = err.response?.data?.message || 'Booking failed. Please try again.';
      alert(msg);
    }
  })

  // (Doctor) Create availability slot
  const createSlotMutation = useMutation({
    mutationFn: (data) => api.post('/availability/', data), // doctor ID is now auto-assigned by backend
    onSuccess: () => {
      alert('Slot created successfully!')
      setSlotData({ date: '', start_time: '', end_time: '' })
      queryClient.invalidateQueries(['myAvailability'])
      queryClient.invalidateQueries(['availability'])
    },
    onError: (err) => alert(err.response?.data?.message || 'Failed to create slot')
  })

  // (Doctor) Delete slot
  const deleteSlotMutation = useMutation({
    mutationFn: (id) => api.delete(`/availability/${id}/`),
    onSuccess: () => {
      queryClient.invalidateQueries(['myAvailability'])
      queryClient.invalidateQueries(['availability'])
    }
  })

  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Sidebar - Shared */}
      <div className="w-80 bg-white border-r border-slate-200 p-8 flex flex-col">
        <div className="flex items-center gap-3 mb-10">
          <div className="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center text-white shadow-xl shadow-blue-100">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-7 w-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
            </svg>
          </div>
          <div>
            <h2 className="text-xl font-black text-slate-900 tracking-tight leading-none">Mini HMS</h2>
            <p className="text-[10px] font-bold text-blue-600 uppercase tracking-widest mt-1">v1.0 Production</p>
          </div>
        </div>

        <div className="flex-1 space-y-8">
          <div className="p-6 bg-gradient-to-br from-slate-50 to-blue-50/20 rounded-3xl border border-slate-100">
            <p className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] mb-3">Health Profile</p>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-white rounded-xl shadow-sm border border-slate-100 flex items-center justify-center text-blue-600 font-bold uppercase">
                {user?.username?.slice(0, 2) || user?.email?.slice(0, 2) || '??'}
              </div>
              <div>
                <p className="text-slate-900 font-bold leading-none">{user?.username || user?.email || 'User'}</p>
                <span className="text-[10px] font-bold px-1.5 py-0.5 bg-blue-600 text-white rounded-md mt-1 inline-block uppercase tracking-wider">{user?.role}</span>
              </div>
            </div>
            
            {user?.google_connected ? (
              <div className="flex items-center gap-2 mt-3 bg-emerald-50 text-emerald-600 px-3 py-1.5 rounded-xl border border-emerald-100">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-emerald-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                  <polyline points="20 6 9 17 4 12" />
                </svg>
                <span className="text-[10px] font-black uppercase tracking-widest leading-none">Calendar Synced</span>
              </div>
            ) : (
              <button 
                onClick={() => window.location.href = 'http://localhost:8000/api/v1/auth/google/init/'}
                className="flex items-center gap-2 mt-3 bg-blue-50 text-blue-600 px-3 py-1.5 rounded-xl border border-blue-100 hover:bg-blue-100 transition-colors w-full group"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-blue-500 group-hover:scale-110 transition-transform" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
                  <line x1="16" y1="2" x2="16" y2="6" />
                  <line x1="8" y1="2" x2="8" y2="6" />
                  <line x1="3" y1="10" x2="21" y2="10" />
                </svg>
                <span className="text-[10px] font-black uppercase tracking-widest leading-none">Connect Google</span>
              </button>
            )}

            {user?.google_email && (
              <p className="text-[11px] text-slate-400 mt-3 font-medium truncate italic">{user?.google_email}</p>
            )}
          </div>


          <nav className="space-y-2">
            <button 
              onClick={() => setActiveView('home')}
              className={`w-full flex items-center gap-3 px-5 py-4 rounded-2xl font-bold transition-all ${
                activeView === 'home' ? 'bg-blue-600 text-white shadow-lg shadow-blue-100' : 'text-slate-400 hover:text-slate-900 hover:bg-slate-50'
              }`}
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z" /><polyline points="9 22 9 12 15 12 15 22" /></svg>
              Dashboard
            </button>
            <button 
              onClick={() => setActiveView('schedule')}
              className={`w-full flex items-center gap-3 px-5 py-4 rounded-2xl font-bold transition-all ${
                activeView === 'schedule' ? 'bg-blue-600 text-white shadow-lg shadow-blue-100' : 'text-slate-400 hover:text-slate-900 hover:bg-slate-50'
              }`}
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2" /><line x1="16" y1="2" x2="16" y2="6" /><line x1="8" y1="2" x2="8" y2="6" /><line x1="3" y1="10" x2="21" y2="10" /></svg>
              My Schedule
            </button>
          </nav>
        </div>

        <button 
          onClick={logout}
          className="mt-6 flex items-center justify-center gap-3 px-5 py-4 bg-red-50 text-red-600 hover:bg-red-100 rounded-2xl font-bold transition-all w-full group"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 group-hover:translate-x-1 transition-transform" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" /></svg>
          Logout Session
        </button>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 p-12 overflow-y-auto">
        <div className="max-w-6xl mx-auto space-y-12">
          <header>
            <div className="flex items-center gap-4 text-emerald-500 mb-2">
              <span className="relative flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
              </span>
              <span className="text-[10px] font-black uppercase tracking-[0.3em]">System Online</span>
            </div>
            <h1 className="text-5xl font-black text-slate-900 tracking-tight">
              {activeView === 'schedule' ? 'My Schedule' : (user?.role === 'DOCTOR' ? 'Physician Dashboard' : 'Patient Care Center')}
              <span className="text-blue-200 ml-2">.</span>
            </h1>
            <p className="text-slate-500 mt-2 font-semibold text-lg">
              {activeView === 'schedule' ? `Manage your upcoming appointments here.` : `Integrated health management for ${user?.username || user?.email}.`}
            </p>
          </header>

          {/* HOME VIEW: DOCTOR */}
          {activeView === 'home' && user.role === 'DOCTOR' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-10">
              {/* Left: Create Slot Form */}
              <div className="lg:col-span-1 space-y-6">
                <section className="bg-white p-8 rounded-[2rem] shadow-xl shadow-slate-200 border border-slate-100 space-y-6">
                  <h3 className="text-xl font-black text-slate-900">Manage Availability</h3>
                  <div className="space-y-4">
                    <div className="space-y-1.5">
                      <label className="text-xs font-bold text-slate-500 ml-1 uppercase tracking-wider">Appointment Date</label>
                      <input 
                        type="date" 
                        className="w-full px-5 py-3 bg-slate-50 border border-slate-100 rounded-2xl focus:ring-4 focus:ring-blue-100 focus:border-blue-600 outline-none transition-all font-bold"
                        value={slotData.date}
                        onChange={e => setSlotData({...slotData, date: e.target.value})}
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <label className="text-xs font-bold text-slate-500 ml-1 uppercase tracking-wider">Start</label>
                        <input 
                          type="time" 
                          className="w-full px-5 py-3 bg-slate-50 border border-slate-100 rounded-2xl focus:ring-4 focus:ring-blue-100 focus:border-blue-600 outline-none transition-all font-bold"
                          value={slotData.start_time}
                          onChange={e => setSlotData({...slotData, start_time: e.target.value})}
                        />
                      </div>
                      <div className="space-y-1.5">
                        <label className="text-xs font-bold text-slate-500 ml-1 uppercase tracking-wider">End</label>
                        <input 
                          type="time" 
                          className="w-full px-5 py-3 bg-slate-50 border border-slate-100 rounded-2xl focus:ring-4 focus:ring-blue-100 focus:border-blue-600 outline-none transition-all font-bold"
                          value={slotData.end_time}
                          onChange={e => setSlotData({...slotData, end_time: e.target.value})}
                        />
                      </div>
                    </div>
                    <button 
                      onClick={() => createSlotMutation.mutate(slotData)}
                      disabled={createSlotMutation.isPending}
                      className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-4 rounded-2xl shadow-lg shadow-blue-100 transition-all transform hover:-translate-y-1"
                    >
                      {createSlotMutation.isPending ? 'Publishing...' : 'Publish Time Slot'}
                    </button>
                  </div>
                </section>

                <section className="bg-white p-8 rounded-[2rem] shadow-xl shadow-slate-200 border border-slate-100 space-y-4">
                  <h3 className="text-sm font-black text-slate-400 uppercase tracking-widest">Active Time Slots</h3>
                  <div className="space-y-3">
                    {mySlots?.map(slot => (
                      <div key={slot.id} className="flex items-center justify-between p-4 bg-slate-50 rounded-2xl border border-slate-100">
                        <div>
                          <p className="text-[10px] font-black text-slate-400">{slot.date}</p>
                          <p className="font-bold text-slate-900">{slot.start_time.slice(0, 5)} - {slot.end_time.slice(0, 5)}</p>
                        </div>
                        <button 
                          onClick={() => deleteSlotMutation.mutate(slot.id)}
                          className="p-2 text-red-500 hover:bg-red-50 rounded-xl transition-colors"
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 6h18m-2 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2" /><line x1="10" y1="11" x2="10" y2="17" /><line x1="14" y1="11" x2="14" y2="17" /></svg>
                        </button>
                      </div>
                    ))}
                    {mySlots?.length === 0 && <p className="text-xs text-slate-400 font-medium italic">No active slots published.</p>}
                  </div>
                </section>
              </div>

              {/* Right: Upcoming Appointments */}
              <div className="lg:col-span-2 space-y-6">
                 <section className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-xl font-black text-slate-900 border-l-4 border-blue-600 pl-4 uppercase tracking-tight">Upcoming Consultations</h3>
                      <span className="bg-blue-50 text-blue-600 px-4 py-1.5 rounded-full font-black text-[10px] uppercase tracking-widest">{doctorAppointments?.length || 0} Total</span>
                    </div>
                    <div className="space-y-4">
                      {doctorAppointments?.map(apt => (
                        <div key={apt.id} className="bg-white p-6 rounded-[2rem] border border-slate-100 shadow-sm flex items-center justify-between hover:shadow-xl transition-shadow group">
                          <div className="flex items-center gap-6">
                            <div className="w-16 h-16 bg-slate-50 rounded-2xl flex flex-col items-center justify-center border border-slate-100 group-hover:bg-blue-50 group-hover:border-blue-100 transition-colors">
                              <span className="text-[10px] font-black text-slate-400 uppercase leading-none mb-1">MAR</span>
                              <span className="text-2xl font-black text-slate-900 leading-none">12</span>
                            </div>
                            <div>
                              <p className="text-sm font-black text-slate-400 uppercase tracking-widest mb-1">Patient Name</p>
                              <h4 className="text-xl font-black text-slate-900">{apt.patient_detail.user.username}</h4>
                              <div className="flex items-center gap-3 mt-1 text-emerald-500 font-bold text-sm">
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>
                                {apt.availability_detail.start_time.slice(0, 5)} - {apt.availability_detail.end_time.slice(0, 5)}
                              </div>
                            </div>
                          </div>
                          <div className="flex flex-col items-end gap-2 text-right">
                             <span className={`px-4 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest ${
                               apt.status === 'PENDING' ? 'bg-orange-50 text-orange-500' : 'bg-emerald-50 text-emerald-500'
                             }`}>
                               {apt.status}
                             </span>
                             <p className="text-[10px] font-bold text-slate-400">ID: {apt.id}</p>
                          </div>
                        </div>
                      ))}
                      {doctorAppointments?.length === 0 && (
                        <div className="p-20 text-center border-2 border-dashed border-slate-200 rounded-[3rem]">
                          <p className="text-slate-400 font-black uppercase tracking-widest">No active consultations found</p>
                        </div>
                      )}
                    </div>
                 </section>
              </div>
            </div>
          )}

          {/* HOME VIEW: PATIENT */}
          {activeView === 'home' && user.role === 'PATIENT' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
              {/* Doctor List */}
              <section className="space-y-6">
                <h3 className="text-xl font-black text-slate-900 border-l-4 border-blue-600 pl-4 uppercase tracking-tight">Available Specialists</h3>
                <div className="grid grid-cols-1 gap-4">
                  {doctorsData?.map(doc => (
                    <button
                      key={doc.id}
                      onClick={() => setSelectedDoctor(doc.id)}
                      className={`p-8 rounded-[2.5rem] text-left transition-all duration-300 border-2 ${
                        selectedDoctor === doc.id 
                        ? 'bg-white border-blue-600 shadow-2xl shadow-blue-100 -translate-y-1' 
                        : 'bg-white border-slate-200 hover:border-blue-300'
                      }`}
                    >
                      <div className="flex items-center gap-6">
                        <div className="w-20 h-20 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-3xl flex items-center justify-center text-blue-600 font-black text-2xl uppercase border border-blue-100">
                          {doc.user.username.slice(0, 2)}
                        </div>
                        <div>
                          <h4 className="font-black text-slate-900 text-2xl">Dr. {doc.user.username}</h4>
                          <span className="text-xs font-black text-blue-600 bg-blue-50 px-4 py-1.5 rounded-full inline-block mt-2 uppercase tracking-[0.15em]">
                            {doc.specialization} • {doc.experience} Years Exp.
                          </span>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </section>

              {/* Slot Selection */}
              <section className="space-y-6">
                <h3 className="text-xl font-black text-slate-900 border-l-4 border-emerald-500 pl-4 uppercase tracking-tight">Schedule Consultation</h3>
                {!selectedDoctor ? (
                  <div className="h-[400px] flex flex-col items-center justify-center bg-slate-100 rounded-[3rem] border-2 border-dashed border-slate-300 text-slate-400">
                    <p className="font-black uppercase tracking-widest text-sm opacity-50">Select a specialist to see slots</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-2 gap-5">
                    {availabilityData?.map(slot => (
                      <div 
                        key={slot.id} 
                        className={`p-6 rounded-[2rem] border-2 transition-all duration-300 group ${
                          slot.booking ? 'bg-slate-100 border-slate-200 opacity-50 grayscale' : 'bg-white border-slate-200 hover:border-emerald-500 hover:shadow-2xl hover:shadow-emerald-100'
                        }`}
                      >
                        <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2 font-mono">{slot.date}</p>
                        <p className="text-2xl font-black text-slate-900">{slot.start_time.slice(0, 5)}</p>
                        <p className="text-sm font-bold text-slate-400 mt-1 uppercase tracking-wider">Ends at {slot.end_time.slice(0, 5)}</p>
                        {!slot.booking && (
                          <button
                            onClick={() => bookingMutation.mutate(slot.id)}
                            disabled={bookingMutation.isPending}
                            className="mt-6 w-full bg-emerald-500 hover:bg-emerald-600 text-white font-black py-3 rounded-2xl text-xs uppercase tracking-widest transition-all shadow-lg shadow-emerald-100 group-hover:scale-[1.02]"
                          >
                            {bookingMutation.isPending ? 'Syncing...' : 'Confirm Slot'}
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </div>
          )}

          {/* SCHEDULE VIEW (SHARED) */}
          {activeView === 'schedule' && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h3 className="text-xl font-black text-slate-900 border-l-4 border-emerald-500 pl-4 uppercase tracking-tight">Confirmed Appointments</h3>
                <span className="bg-emerald-50 text-emerald-600 px-4 py-1.5 rounded-full font-black text-[10px] uppercase tracking-widest">
                  {(user.role === 'DOCTOR' ? doctorAppointments : patientAppointments)?.length || 0} Appointments Found
                </span>
              </div>
              
              <div className="grid grid-cols-1 gap-4">
                {(user.role === 'DOCTOR' ? doctorAppointments : patientAppointments)?.map(apt => (
                  <div key={apt.id} className="bg-white p-8 rounded-[2.5rem] border border-slate-100 shadow-sm flex items-center justify-between hover:shadow-2xl transition-shadow group">
                    <div className="flex items-center gap-8">
                      <div className="w-20 h-20 bg-slate-50 rounded-3xl flex flex-col items-center justify-center border border-slate-100 group-hover:bg-blue-50 group-hover:border-blue-100 transition-colors">
                        <p className="text-[10px] font-black text-slate-400 uppercase leading-none mb-1">{apt.availability_detail.date.split('-')[1]}</p>
                        <p className="text-3xl font-black text-slate-900 leading-none">{apt.availability_detail.date.split('-')[2]}</p>
                      </div>
                      <div>
                        <p className="text-xs font-black text-slate-400 uppercase tracking-widest mb-1">
                          {user.role === 'DOCTOR' ? 'Patient' : 'Specialist'}
                        </p>
                        <h4 className="text-2xl font-black text-slate-900">
                          {user.role === 'DOCTOR' ? apt.patient_detail.user.username : `Dr. ${apt.doctor_detail.user.username}`}
                        </h4>
                        <div className="flex items-center gap-4 mt-2">
                          <span className="flex items-center gap-2 text-emerald-500 font-bold text-sm bg-emerald-50 px-3 py-1 rounded-lg">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>
                            {apt.availability_detail.start_time.slice(0, 5)} - {apt.availability_detail.end_time.slice(0, 5)}
                          </span>
                          <span className="text-slate-400 text-sm font-bold">{apt.availability_detail.date}</span>
                        </div>
                      </div>
                    </div>
                    <div className="text-right flex flex-col items-end gap-3">
                      <span className={`px-5 py-2 rounded-full text-[10px] font-black uppercase tracking-widest ${
                        apt.status === 'PENDING' ? 'bg-orange-50 text-orange-500' : 'bg-blue-50 text-blue-500'
                      }`}>
                        {apt.status}
                      </span>
                      <p className="text-[10px] font-black text-slate-300 uppercase letter tracking-widest">ID: {apt.id}</p>
                    </div>
                  </div>
                ))}
                {(user.role === 'DOCTOR' ? doctorAppointments : patientAppointments)?.length === 0 && (
                  <div className="p-20 text-center border-2 border-dashed border-slate-200 rounded-[3rem] bg-white">
                    <p className="text-slate-400 font-black uppercase tracking-widest">Your schedule is currently clear</p>
                    <button onClick={() => setActiveView('home')} className="mt-6 text-blue-600 font-bold text-sm hover:underline">
                      {user.role === 'DOCTOR' ? 'Publish some slots' : 'Browse specialists'}
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
