using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

public class TeleportationActivator : MonoBehaviour
{
    public XRRayInteractor teleportInteractor;
    public InputActionProperty teleportActivatorAction;

    public bool allowTeleport;
    private void Start()
    {
        InitializeTeleportRay(); 
    }

    private void Update()
    {
        HideTeleportRayWhenReleased(); 
    }

   
    private void InitializeTeleportRay()
    {
        teleportInteractor.gameObject.SetActive(false);
        teleportActivatorAction.action.performed += Action_performed;
    }


    private void Action_performed(InputAction.CallbackContext context)
    {
        if (!allowTeleport) return;
        teleportInteractor.gameObject.SetActive(true);
    }

    private void HideTeleportRayWhenReleased()
    {
        if (teleportActivatorAction.action.WasReleasedThisFrame())
        {
            teleportInteractor.gameObject.SetActive(false);
        }
    }

    private void OnDestroy()
    {
        teleportActivatorAction.action.performed -= Action_performed; 
    }
}