import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../util/api';
import TaskModal from './modals/TaskModal';

export default function ListView() {
  const { listId } = useParams();
  const qClient = useQueryClient();
  const [openTaskId, setOpenTaskId] = useState<number | null>(null);
  const { data: tasks } = useQuery({
    queryKey: ['tasks', listId],
    queryFn: () => api.get(`/lists/${listId}/tasks`).then(r => r.data),
    enabled: !!listId
  });
  const createMutation = useMutation({
    mutationFn: (data: any) => api.post('/tasks', data).then(r => r.data),
    onSuccess: () => qClient.invalidateQueries({queryKey:['tasks', listId]})
  })

  return (
    <div>
      <h1>List #{listId}</h1>
      <form onSubmit={e => { e.preventDefault(); const fd = new FormData(e.currentTarget); createMutation.mutate({ list_id: Number(listId), title: fd.get('title'), priority: 5 }); e.currentTarget.reset(); }}>
        <input name="title" placeholder="New task" required />
        <button type="submit">Add</button>
      </form>
      <ul>
        {tasks?.map((t:any) => (
          <li key={t.id} style={{cursor:'pointer'}} onClick={() => setOpenTaskId(t.id)}>
            {t.title} {t.due_date ? `(${t.due_date})` : ''}
          </li>
        ))}
      </ul>
      {openTaskId && <TaskModal taskId={openTaskId} onClose={() => setOpenTaskId(null)} />}
    </div>
  );
}
