import React, { useEffect, useRef } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../util/api';
import Sortable from 'sortablejs';

export default function KanbanBoard() {
  const qc = useQueryClient();
  const { data: lists } = useQuery({ queryKey:['lists'], queryFn: () => api.get('/lists').then(r=>r.data)});
  const tasksQueries = (lists||[]).map((l:any) => ({ key: ['tasks', l.id], listId: l.id }));
  const tasksData = tasksQueries.map(q => ({ listId: q.listId, data: (qc.getQueryData(q.key) as any[]) || [] }));
  // prefetch tasks
  tasksQueries.forEach(q => {
    useQuery({ queryKey: q.key, queryFn: () => api.get(`/lists/${q.listId}/tasks`).then(r=>r.data), enabled: !!lists });
  });

  const reorder = useMutation({ mutationFn: ({listId, order}:{listId:number, order:number[]}) => api.post(`/lists/${listId}/reorder`, {order}).then(r=>r.data), onSuccess: (_, vars) => qc.invalidateQueries({queryKey:['tasks', vars.listId]}) });

  const containerRefs = useRef<Record<number, HTMLElement | null>>({});

  useEffect(() => {
    (lists||[]).forEach((l:any) => {
      const el = containerRefs.current[l.id];
      if (el && !el.getAttribute('data-sortable-init')) {
        el.setAttribute('data-sortable-init', '1');
        Sortable.create(el, {
          group: 'kanban',
          animation: 150,
          onEnd: evt => {
            const listId = Number(el.dataset.listId);
            const order = Array.from(el.querySelectorAll('[data-task-id]')).map(e => Number((e as HTMLElement).dataset.taskId));
            reorder.mutate({ listId, order });
          }
        });
      }
    });
  }, [lists, tasksData]);

  return (
    <div style={{display:'flex', gap:'1rem', alignItems:'flex-start'}}>
      {lists?.map((l:any) => (
        <div key={l.id} style={{flex:1, background:'#f5f5f5', padding:'.5rem', borderRadius:6}}>
          <h3>{l.name}</h3>
          <div ref={el => containerRefs.current[l.id] = el} data-list-id={l.id} style={{minHeight:50}}>
            {(qc.getQueryData(['tasks', l.id]) as any[] | undefined)?.map(t => (
              <div key={t.id} data-task-id={t.id} style={{background:'#fff', marginBottom:'.5rem', padding:'.5rem', borderRadius:4}}>
                {t.title}
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
