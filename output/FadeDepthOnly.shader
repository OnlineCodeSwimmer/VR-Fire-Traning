// 新增文件 FadeDepthOnly.shader。给透明淡出物品写入最近表面的深度。
Shader "Custom/FadeDepthOnly"
{
    Properties { _BaseColor("Base Color", Color) = (1, 1, 1, 1) }

    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull Back

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
            CBUFFER_END

            struct Attributes
            {
                float3 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                Varyings output = (Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = GetVertexPositionInputs(input.positionOS).positionCS;
                return output;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                clip(_BaseColor.a - 0.001h); // 完全淡出时跳过深度写入。
                return 0;
            }
            ENDHLSL
        }
    }
}