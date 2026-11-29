using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

public class GrabHoverHighlight : MonoBehaviour
{
    [SerializeField] private Outline[] outlines;
    private XRGrabInteractable grab;

    private void Awake()
    {
        Initialize();
    }

    private void Update()
    {
        RefreshHighlight();
    }

    private void OnDisable()
    {
        SetHighlight(false);
    }

    private void Initialize()
    {
        grab = GetComponent<XRGrabInteractable>();
    }

    private void RefreshHighlight()
    {
        Transform parent = transform.parent;
        XRGrabInteractable parentGrab = parent != null ? parent.GetComponentInParent<XRGrabInteractable>(true) : null; 
        bool parentHovered = parentGrab != null && parentGrab.isHovered && !parentGrab.isSelected; 
        SetHighlight((grab.isHovered || parentHovered) && !grab.isSelected); 
    }

    private void SetHighlight(bool active)
    {
        foreach (Outline outline in outlines)
        {
            if (outline.enabled != active)
            {
                outline.enabled = active;
            }
        }
    }
}
