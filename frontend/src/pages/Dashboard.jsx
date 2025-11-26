import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useNotification } from '../context/NotificationContext';
import '../styles.css';

function Dashboard() {
  const [users, setUsers] = useState([]);
  const [filteredUsers, setFilteredUsers] = useState([]);
  const [search, setSearch] = useState('');
  const [stateFilter, setStateFilter] = useState('');
  const [cityFilter, setCityFilter] = useState('');
  const [editUser, setEditUser] = useState(null);
  const [viewUser, setViewUser] = useState(null);
  const navigate = useNavigate();
  const { showNotification } = useNotification();

  const api = axios.create({
    baseURL: 'http://localhost:8000',
    headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` }
  });

  useEffect(() => {
    fetchUsers();
  }, []);

  useEffect(() => {
    let filtered = users;
    if (search) filtered = filtered.filter(u => u.name.toLowerCase().includes(search.toLowerCase()) || u.email.toLowerCase().includes(search.toLowerCase()));
    if (stateFilter) filtered = filtered.filter(u => u.state === stateFilter);
    if (cityFilter) filtered = filtered.filter(u => u.city === cityFilter);
    setFilteredUsers(filtered);
  }, [search, stateFilter, cityFilter, users]);

  const fetchUsers = async () => {
    try {
      const { data } = await api.get('/api/users');
      setUsers(data);
      setFilteredUsers(data);
    } catch (err) {
      if (err.response?.status === 401) navigate('/login');
    }
  };

  const deleteUser = async (id) => {
    if (!confirm('Delete this user?')) return;
    try {
      await api.delete(`/api/users/${id}`);
      showNotification('User deleted successfully', 'success');
      fetchUsers();
    } catch (err) {
      showNotification('Delete failed', 'error');
    }
  };

  const updateUser = async (e) => {
    e.preventDefault();
    const formData = new FormData();
    Object.keys(editUser).forEach(key => {
      if (key !== 'id' && key !== 'profile_image' && editUser[key]) formData.append(key, editUser[key]);
    });
    if (editUser.newImage) formData.append('profile_image', editUser.newImage);

    try {
      await api.put(`/api/users/${editUser.id}`, formData);
      showNotification('User updated successfully', 'success');
      setEditUser(null);
      fetchUsers();
    } catch (err) {
      showNotification(err.response?.data?.detail || 'Update failed', 'error');
    }
  };

  const logout = () => {
    localStorage.clear();
    showNotification('Logged out successfully', 'success');
    setTimeout(() => navigate('/login'), 500);
  };

  return (
    <div className="dashboard">
      <div className="header">
        <h1>Admin Dashboard</h1>
        <button onClick={logout}>Logout</button>
      </div>

      <div className="filters">
        <input type="text" placeholder="Search by name or email" value={search} onChange={(e) => setSearch(e.target.value)} />
        <input type="text" placeholder="Filter by state" value={stateFilter} onChange={(e) => setStateFilter(e.target.value)} />
        <input type="text" placeholder="Filter by city" value={cityFilter} onChange={(e) => setCityFilter(e.target.value)} />
        <button onClick={() => { setSearch(''); setStateFilter(''); setCityFilter(''); }}>Clear</button>
      </div>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Image</th>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>State</th>
            <th>City</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {filteredUsers.map(user => (
            <tr key={user.id}>
              <td>{user.id}</td>
              <td>{user.profile_image && <img src={`http://localhost:8000${user.profile_image}`} alt="" width="40" />}</td>
              <td>{user.name}</td>
              <td>{user.email}</td>
              <td>{user.phone}</td>
              <td>{user.state}</td>
              <td>{user.city}</td>
              <td>
                <button onClick={() => setViewUser(user)}>View</button>
                <button onClick={() => setEditUser(user)}>Edit</button>
                <button onClick={() => deleteUser(user.id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {viewUser && (
        <div className="modal" onClick={() => setViewUser(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>User Details</h2>
            {viewUser.profile_image && <img src={`http://localhost:8000${viewUser.profile_image}`} alt="" width="100" />}
            <p><strong>Name:</strong> {viewUser.name}</p>
            <p><strong>Email:</strong> {viewUser.email}</p>
            <p><strong>Phone:</strong> {viewUser.phone}</p>
            <p><strong>Address:</strong> {viewUser.address}</p>
            <p><strong>State:</strong> {viewUser.state}</p>
            <p><strong>City:</strong> {viewUser.city}</p>
            <p><strong>Country:</strong> {viewUser.country}</p>
            <p><strong>Pincode:</strong> {viewUser.pincode}</p>
            <p><strong>Role:</strong> {viewUser.role}</p>
            <button onClick={() => setViewUser(null)}>Close</button>
          </div>
        </div>
      )}

      {editUser && (
        <div className="modal" onClick={() => setEditUser(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>Edit User</h2>
            <form onSubmit={updateUser}>
              <input type="text" placeholder="Name" value={editUser.name} onChange={(e) => setEditUser({ ...editUser, name: e.target.value })} />
              <input type="email" placeholder="Email" value={editUser.email} onChange={(e) => setEditUser({ ...editUser, email: e.target.value })} />
              <input type="text" placeholder="Phone" value={editUser.phone} onChange={(e) => setEditUser({ ...editUser, phone: e.target.value })} />
              <input type="text" placeholder="State" value={editUser.state} onChange={(e) => setEditUser({ ...editUser, state: e.target.value })} />
              <input type="text" placeholder="City" value={editUser.city} onChange={(e) => setEditUser({ ...editUser, city: e.target.value })} />
              <input type="text" placeholder="Country" value={editUser.country} onChange={(e) => setEditUser({ ...editUser, country: e.target.value })} />
              <input type="text" placeholder="Pincode" value={editUser.pincode} onChange={(e) => setEditUser({ ...editUser, pincode: e.target.value })} />
              <input type="text" placeholder="Address" value={editUser.address || ''} onChange={(e) => setEditUser({ ...editUser, address: e.target.value })} />
              <input type="file" accept="image/jpeg,image/png" onChange={(e) => setEditUser({ ...editUser, newImage: e.target.files[0] })} />
              <button type="submit">Update</button>
              <button type="button" onClick={() => setEditUser(null)}>Cancel</button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
