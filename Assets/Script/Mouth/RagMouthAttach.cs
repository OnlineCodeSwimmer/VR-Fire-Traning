using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

public class RagMouthAttach : MonoBehaviour
{
    [Header("Material")]
    //Material
    public Material wetMaterial;

    private void OnTriggerStay(Collider other)
    {
        if (!other.TryGetComponent(out MeshRenderer rag) || rag.sharedMaterial != wetMaterial) return; 
        if (!other.TryGetComponent(out XRGrabInteractable grab) || !grab.isSelected) return; 

        grab.enabled = false; 
        other.attachedRigidbody.detectCollisions = false; 
        other.attachedRigidbody.isKinematic = true;
        rag.transform.SetParent(transform, false);
        rag.transform.localPosition = Vector3.zero;
        rag.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        GetComponent<BoxCollider>().enabled = false;

        GameManager.instance.hasWetRag = true;
    }
}
