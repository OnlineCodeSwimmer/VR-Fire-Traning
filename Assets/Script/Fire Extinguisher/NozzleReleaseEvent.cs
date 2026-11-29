using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class NozzleReleaseEvent : MonoBehaviour
{
    public Transform nozzleDock; 

    private Rigidbody body;
    private Transform initialParent;

    private void Awake()
    {
        InitializeNozzle();
    }

    
    private void InitializeNozzle()
    {
        body = GetComponent<Rigidbody>();
        initialParent = transform.parent;
    }

    public void ReturnToDock() //Select Exited Event
    {
        body.isKinematic = true; 
        body.useGravity = false;
        transform.SetParent(initialParent, true); 
        transform.SetPositionAndRotation(nozzleDock.position, nozzleDock.rotation); 
    }
}
