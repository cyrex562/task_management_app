import React, { useState } from 'react';
import ModalPortal from './ModalPortal';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../../util/api';
import RecurrenceModal from './RecurrenceModal';

export default function TaskModal({ taskId, onClose }: { taskId: number, onClose: () => void }) {
  const qc = useQueryClient();
  const { data: task } = useQuery({ queryKey:['task', taskId], queryFn: () => api.get(`/tasks/${taskId}`).then(r=>r.data)});
  const { data: labels } = useQuery({ queryKey:['labels'], queryFn: () => api.get('/labels').then(r=>r.data) });
  const update = useMutation({ mutationFn: (patch: any) => api.patch(`/tasks/${taskId}`, patch).then(r=>r.data), onSuccess: () => { qc.invalidateQueries({queryKey:['task', taskId]}); qc.invalidateQueries(); }});
  const assignLabel = useMutation({ mutationFn: (label_id:number) => api.post(`/tasks/${taskId}/labels`, { label_id }).then(r=>r.data), onSuccess: () => { qc.invalidateQueries({queryKey:['task', taskId]}); }});
  const removeLabel = useMutation({ mutationFn: (label_id:number) => api.delete(`/tasks/${taskId}/labels/${label_id}`).then(r=>r.data), onSuccess: () => { qc.invalidateQueries({queryKey:['task', taskId]}); }});
  const [showRecurrence, setShowRecurrence] = useState(false);

  if (!task) return null;
  return (
    <ModalPortal>
      <div style={backdropStyle} onClick={onClose}>
        <div style={modalStyle} onClick={e=>e.stopPropagation()}>
          <h2>Edit Task</h2>
          <form onSubmit={e => { e.preventDefault(); const fd = new FormData(e.currentTarget); update.mutate({ title: fd.get('title'), priority: fd.get('priority'), due_date: fd.get('due_date') }); }}>
            <label>Title <input name="title" defaultValue={task.title} /></label><br />
            <label>Priority <input name="priority" type="number" min={1} max={9} defaultValue={task.priority} /></label><br />
            <label>Due <input name="due_date" type="date" defaultValue={task.due_date || ''} /></label><br />
            <div style={{margin:'0.5rem 0'}}>
              <div style={{fontWeight:600}}>Labels</div>
              <div style={{display:'flex', gap:'.25rem', flexWrap:'wrap'}}>
                {task.labels.map((ln:string) => {
                  const labelObj = labels?.find((l:any)=>l.name===ln);
                  return <span key={ln} style={{background:'#eee', padding:'.15rem .4rem', borderRadius:4, display:'flex', alignItems:'center', gap:4}}>{ln}<button type="button" onClick={()=> labelObj && removeLabel.mutate(labelObj.id)} style={{background:'none', border:'none', cursor:'pointer'}}>×</button></span>;
                })}
                <select onChange={e=> { const id = Number(e.target.value); if (id) assignLabel.mutate(id); e.target.value=''; }}>
                  <option value="">+ add</option>
                  {labels?.filter((l:any)=> !task.labels.includes(l.name)).map((l:any)=>(<option key={l.id} value={l.id}>{l.name}</option>))}
                </select>
              </div>
            </div>
            <div style={{display:'flex', gap:'.5rem'}}>
              <button type="submit">Save</button>
              <button type="button" onClick={()=>{ update.mutate({completed: !task.completed}); }}>Mark {task.completed? 'Incomplete':'Complete'}</button>
              <button type="button" onClick={()=> setShowRecurrence(true)}>Recurrence</button>
              <button type="button" onClick={onClose}>Close</button>
            </div>
          </form>
        </div>
      </div>
      {showRecurrence && <RecurrenceModal taskId={taskId} onClose={()=> setShowRecurrence(false)} />}
    </ModalPortal>
  );
}

const backdropStyle: React.CSSProperties = { position:'fixed', inset:0, background:'rgba(0,0,0,.4)', display:'flex', justifyContent:'center', alignItems:'center'};
const modalStyle: React.CSSProperties = { background:'#fff', padding:'1rem', borderRadius:8, width:400, maxWidth:'90%' };
