import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store/store';
import PatientDashboard from '../components/PatientDashboard';
import PharmacyDashboard from '../components/PharmacyDashboard';
import DeliveryDashboard from '../components/DeliveryDashboard';

const Dashboard: React.FC = () => {
  const user = useSelector((state: RootState) => state.auth.user);

  // Route to the appropriate dashboard based on user role
  switch (user?.role) {
    case 'patient':
      return <PatientDashboard />;
    case 'pharmacy':
      return <PharmacyDashboard />;
    case 'delivery_partner':
      return <DeliveryDashboard />;
    default:
      return <PatientDashboard />; // Default to patient dashboard
  }
};

export default Dashboard;