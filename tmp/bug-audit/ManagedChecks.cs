using System;
using System.IO;
using System.Reflection;

class ManagedChecks
{
    static int callbackCount;
    static void CountCallback(float value) { callbackCount++; }
    static int Main()
    {
        string root = Directory.GetCurrentDirectory();
        string engine = "D:/2022.3.62f1c1/Editor/Data/Managed/UnityEngine";
        AppDomain.CurrentDomain.AssemblyResolve += (sender, args) =>
        {
            string file = new AssemblyName(args.Name).Name + ".dll";
            foreach (string dir in new[] { engine, Path.Combine(root, "Library/ScriptAssemblies") })
            {
                string path = Path.Combine(dir, file);
                if (File.Exists(path)) return Assembly.LoadFrom(path);
            }
            return null;
        };
        var core = Assembly.LoadFrom(Path.Combine(engine, "UnityEngine.CoreModule.dll"));
        var vector3 = core.GetType("UnityEngine.Vector3", true);
        var target = Activator.CreateInstance(vector3, new object[] { 0f, 0f, 0.05f });
        var result = vector3.GetMethod("ClampMagnitude").Invoke(null, new[] { target, (object)0.15f });
        float magnitude = (float)vector3.GetProperty("magnitude").GetValue(result);
        Console.WriteLine("POKE_MINIMUM: requested minimum=0.15, actual magnitude=" + magnitude);
        if (Math.Abs(magnitude - 0.05f) > 0.00001f) return 1;
        var toolkit = Assembly.LoadFrom(Path.Combine(root, "Library/ScriptAssemblies/Unity.XR.Interaction.Toolkit.dll"));
        var vector2 = core.GetType("UnityEngine.Vector2", true);
        var readerType = toolkit.GetType("UnityEngine.XR.Interaction.Toolkit.Inputs.Readers.XRInputValueReader`1", true).MakeGenericType(vector2);
        var reader = Activator.CreateInstance(readerType);
        var input = readerType.GetMethod("ReadValue").Invoke(reader, null);
        Console.WriteLine("UNASSIGNED_MOVE_INPUT: mode=" + readerType.GetProperty("inputSourceMode").GetValue(reader) + ", x=" + vector2.GetField("x").GetValue(input) + ", y=" + vector2.GetField("y").GetValue(input));
        if ((float)vector2.GetField("x").GetValue(input) != 0f || (float)vector2.GetField("y").GetValue(input) != 0f) return 2;
        var eventType = core.GetType("UnityEngine.Events.UnityEvent`1", true).MakeGenericType(typeof(float));
        var unityEvent = Activator.CreateInstance(eventType);
        var add = eventType.GetMethod("AddListener");
        var callback = Delegate.CreateDelegate(add.GetParameters()[0].ParameterType, typeof(ManagedChecks).GetMethod("CountCallback", BindingFlags.Static | BindingFlags.NonPublic));
        for (int i = 0; i < 3; i++) add.Invoke(unityEvent, new object[] { callback });
        eventType.GetMethod("Invoke").Invoke(unityEvent, new object[] { 0.5f });
        Console.WriteLine("REPEATED_VIDEO_ENABLE: registrations=3, callback calls=" + callbackCount);
        if (callbackCount != 3) return 3;
        return 0;
    }
}
