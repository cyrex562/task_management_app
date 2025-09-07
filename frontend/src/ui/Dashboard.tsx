import React from 'react';
import { useQuery } from '@tanstack/react-query';
import api from '../util/api';
import { Link } from 'react-router-dom';

export default function Dashboard() {
  const { data: lists } = useQuery({ queryKey: ['lists'], queryFn: () => api.get('/lists').then(r => r.data) });
  return (
    <div>
      <h1>Dashboard</h1>
      <h2>Your Lists</h2>
      <ul>
        {lists?.map((l: any) => (<li key={l.id}><Link to={`/lists/${l.id}`}>{l.name}</Link></li>))}
      </ul>
    </div>
  );
}
