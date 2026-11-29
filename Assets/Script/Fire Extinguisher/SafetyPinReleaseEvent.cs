using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

public class SafetyPinReleaseEvent : MonoBehaviour
{
    //ariable to check whether the pin has been pulled out
    public Transform pullAxis;
    public float pullDistance = 0.075f;
    public bool IsPulledOut;

    //Initial Record
    private Transform initialParent;
    private Vector3 initialPosition;
    private Quaternion initialRotation;

    //Some Component
    private Rigidbody body;
    private XRGrabInteractable grab;


    private void Awake()
    {
        InitializePin();
    }


    private void Update()
    {
        if (grab.isSelected)
        {
            CheckDistance();
        }

    }




    private void InitializePin()
    {
        body = GetComponent<Rigidbody>();
        grab = GetComponent<XRGrabInteractable>();
        initialParent = transform.parent;
        initialPosition = transform.localPosition;
        initialRotation = transform.localRotation;
    }

    private void CheckDistance()
    {
        float distance = Vector3.Dot(transform.position - pullAxis.position, pullAxis.forward);
        if (distance >= pullDistance) IsPulledOut = true;
    }

    public void ReleasePin() //Select Exit Event 
    {
        CheckDistance(); 
        body.isKinematic = !IsPulledOut; 
        body.useGravity = IsPulledOut;
        if (IsPulledOut)
        {
            transform.SetParent(null);
            return;
        }
        transform.SetParent(initialParent); 
        transform.localPosition = initialPosition; 
        transform.localRotation = initialRotation; 
    }

}
